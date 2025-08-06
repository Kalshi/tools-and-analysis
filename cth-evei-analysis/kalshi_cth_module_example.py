# kalshi_cth_module_example.py

from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional, Dict
import logging
import sys
import re
import csv

# Configurar logging a archivo y consola
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('kalshi_analysis.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class Market:
    """Representa un mercado de Kalshi con datos relevantes."""
    event_ticker: str
    series_ticker: str
    close_time: str
    yes_bid: float
    yes_ask: float
    expiration_value: Optional[str]
    floor_strike: Optional[float] = None
    subtitle: Optional[str] = ""

    def __post_init__(self):
        """Valida los valores de yes_bid y yes_ask al crear el objeto."""
        if not (0 <= self.yes_bid <= 100 and 0 <= self.yes_ask <= 100):
            logger.error(f"Invalid bid/ask for {self.event_ticker}: {self.yes_bid}, {self.yes_ask}")
            raise ValueError("Bid and ask must be between 0 and 100")
        if self.yes_ask < self.yes_bid:
            logger.error(f"Invalid market: yes_ask ({self.yes_ask}) is less than yes_bid ({self.yes_bid})")
            raise ValueError("yes_ask must not be less than yes_bid")

@dataclass
class CTH_EVEI_Values:
    """Valores calculados por los módulos CTH y EVEI."""
    cth_score: float
    evei_score: float
    cth_consensus_value: float
    cth_deviation: float

@dataclass
class CPIRelease:
    """Representa una publicación de CPI con mercados asociados y valores CTH."""
    close_date: datetime
    true_cpi_value: Optional[float]
    markets: List[Market]
    cth_values: Optional[CTH_EVEI_Values] = None

    def target(self, market: Market) -> float:
        """Calcula el valor objetivo (strike + 0.1) para un mercado."""
        try:
            if market.floor_strike is not None:
                return market.floor_strike + 0.1
            if not market.subtitle:
                logger.warning(f"No subtitle for market {market.event_ticker}")
                return 0.0
            # Extraer valor numérico (e.g., "0.3") usando regex
            match = re.search(r'(\d+\.\d+)%|\d+\.\d+', market.subtitle)
            if not match:
                logger.error(f"Invalid subtitle format in {market.event_ticker}: {market.subtitle}")
                return 0.0
            value = float(match.group(1) or match.group(0))
            return value + 0.1
        except (ValueError, AttributeError) as e:
            logger.error(f"Error calculating target for {market.event_ticker}: {e}")
            return 0.0

    def kalshi_consensus(self) -> float:
        """Calcula el consenso de Kalshi basado en los precios de mercado."""
        try:
            sorted_markets = sorted(self.markets, key=self.target)
            consensus = 0.0
            accounted_probability = 0.0
            for market in reversed(sorted_markets):
                if market.yes_ask - market.yes_bid > 10:
                    logger.debug(f"Skipping market {market.event_ticker}: spread too wide")
                    continue
                probability = (market.yes_ask + market.yes_bid) / 2
                unaccounted_probability = max(0, probability - accounted_probability)
                target = self.target(market)
                consensus += target * unaccounted_probability / 100
                accounted_probability += unaccounted_probability
            if 0 < accounted_probability < 1:
                consensus /= accounted_probability
            return consensus
        except Exception as e:
            logger.error(f"Error calculating Kalshi consensus: {e}")
            return 0.0

class AuthedApiInstance:
    def get_markets(self, series_ticker: str, limit: int) -> 'MockResponse':
        """Simula la obtención de mercados desde la API de Kalshi."""
        logger.info(f"Fetching markets for series_ticker: {series_ticker}")
        market_data = [
            Market(
                event_ticker="CPI-JUN24",
                series_ticker=series_ticker,
                close_time="2024-07-11T12:30:00Z",
                yes_bid=30.0,
                yes_ask=35.0,
                expiration_value="0.3%",
                subtitle="Will CPI growth be >0.3% in June?"
            ),
            Market(
                event_ticker="CPI-JUN24",
                series_ticker=series_ticker,
                close_time="2024-07-11T12:30:00Z",
                yes_bid=60.0,
                yes_ask=65.0,
                expiration_value="0.3%",
                subtitle="Will CPI growth be >0.2% in June?"
            ),
            Market(
                event_ticker="CPI-MAY24",
                series_ticker=series_ticker,
                close_time="2024-06-12T12:30:00Z",
                yes_bid=40.0,
                yes_ask=45.0,
                expiration_value="0.3%",
                subtitle="Will CPI growth be >0.4% in May?"
            ),
            Market(
                event_ticker="CPI-MAY24",
                series_ticker=series_ticker,
                close_time="2024-06-12T12:30:00Z",
                yes_bid=70.0,
                yes_ask=75.0,
                expiration_value="0.3%",
                subtitle="Will CPI growth be >0.2% in May?"
            )
        ]
        return MockResponse(market_data)

class MockResponse:
    def __init__(self, markets_list: List[Market]):
        self.markets = markets_list

def parse_datetime(date_str: str) -> Optional[datetime]:
    """Parsea una cadena de fecha ISO de manera segura."""
    try:
        date_str = date_str.replace('Z', '+00:00')
        return datetime.fromisoformat(date_str)
    except (ValueError, TypeError) as e:
        logger.error(f"Error parsing datetime {date_str}: {e}")
        return None

def calculate_cth_and_evei(event_ticker: str) -> Optional[CTH_EVEI_Values]:
    """Calcula los puntajes CTH y EVEI para un evento."""
    logger.info(f"Starting CTH analysis for event: {event_ticker}")
    try:
        factors = {
            "JUN24": {"socio_historical": 0.1, "political": 0.2, "economic": 0.5},
            "MAY24": {"socio_historical": -0.3, "political": 0.1, "economic": 0.2}
        }
        month = event_ticker.split('-')[-1]
        context = factors.get(month, factors["MAY24"])

        cth_score = (
            context["socio_historical"] * 0.2 +
            context["political"] * 0.4 +
            context["economic"] * 0.4
        )

        evei_score = abs(cth_score) * 2
        cth_consensus_value = 0.25 + (cth_score * 0.5)
        cth_deviation = cth_score

        logger.info(f"CTH analysis completed: CTH Score={cth_score:.2f}, EVEI Score={evei_score:.2f}")
        return CTH_EVEI_Values(
            cth_score=cth_score,
            evei_score=evei_score,
            cth_consensus_value=cth_consensus_value,
            cth_deviation=cth_deviation
        )
    except Exception as e:
        logger.error(f"Error in CTH/EVEI calculation for {event_ticker}: {e}")
        return None

def save_results_to_csv(cpi_releases: Dict[str, CPIRelease], filename: str = "cpi_analysis.csv") -> None:
    """Guarda los resultados del análisis en un archivo CSV."""
    try:
        with open(filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([
                "Event Ticker", "CTH Score", "EVEI Score", "CTH Prediction",
                "Kalshi Consensus", "True CPI", "CTH Surprise", "Kalshi Surprise"
            ])
            for ticker, release in cpi_releases.items():
                cth_vals = release.cth_values
                if cth_vals is None:
                    continue
                writer.writerow([
                    ticker,
                    f"{cth_vals.cth_score:.2f}",
                    f"{cth_vals.evei_score:.2f}",
                    f"{cth_vals.cth_consensus_value:.2f}%",
                    f"{release.kalshi_consensus():.2f}%",
                    f"{release.true_cpi_value:.2f}%" if release.true_cpi_value else "N/A",
                    f"{(release.true_cpi_value - cth_vals.cth_consensus_value):.2f}" if release.true_cpi_value else "N/A",
                    f"{(release.true_cpi_value - release.kalshi_consensus()):.2f}" if release.true_cpi_value else "N/A"
                ])
        logger.info(f"Results saved to {filename}")
    except Exception as e:
        logger.error(f"Error saving results to CSV: {e}")

def run_kalshi_cth_analysis(series_ticker: str) -> None:
    """Ejecuta el análisis CTH para una serie de mercados de Kalshi."""
    logger.info(f"Starting analysis for series: {series_ticker}")
    try:
        kalshi_api = AuthedApiInstance()
        markets = kalshi_api.get_markets(series_ticker=series_ticker, limit=1000).markets
        cpi_releases: Dict[str, CPIRelease] = {}

        for market in markets:
            if "CPI-" not in market.event_ticker:
                logger.debug(f"Skipping non-CPI market: {market.event_ticker}")
                continue
            event_ticker = market.event_ticker
            close_date = parse_datetime(market.close_time)
            if close_date is None:
                logger.warning(f"Skipping market {event_ticker} due to invalid close_time")
                continue
            try:
                true_cpi_value = float(market.expiration_value.replace("%", "")) if market.expiration_value else None
            except (ValueError, AttributeError) as e:
                logger.error(f"Error parsing expiration_value for {event_ticker}: {e}")
                true_cpi_value = None

            if event_ticker not in cpi_releases:
                cpi_releases[event_ticker] = CPIRelease(close_date, true_cpi_value, [])
            cpi_releases[event_ticker].markets.append(market)

        if not cpi_releases:
            logger.warning("No valid CPI releases found")
            return

        for ticker, cpi_release in cpi_releases.items():
            cth_vals = calculate_cth_and_evei(ticker)
            if cth_vals is None:
                logger.warning(f"Skipping analysis for {ticker} due to CTH/EVEI calculation failure")
                continue
            cpi_release.cth_values = cth_vals
            kalshi_consensus = cpi_release.kalshi_consensus()

            logger.info(f"\n--- Analysis Results for {ticker} ---")
            logger.info(f"CTH Contextual Score: {cth_vals.cth_score:.2f}")
            logger.info(f"EVEI Score: {cth_vals.evei_score:.2f}")
            logger.info(f"CTH CPI Prediction: {cth_vals.cth_consensus_value:.2f}%")
            logger.info(f"Kalshi Consensus: {kalshi_consensus:.2f}%")
            logger.info(f"Difference (CTH - Kalshi): {(cth_vals.cth_consensus_value - kalshi_consensus):.2f}%")

            if cpi_release.true_cpi_value is not None:
                logger.info(f"True CPI Value: {cpi_release.true_cpi_value:.2f}%")
                logger.info(f"CTH Surprise (True - CTH): {(cpi_release.true_cpi_value - cth_vals.cth_consensus_value):.2f}")
                logger.info(f"Kalshi Surprise (True - Consensus): {(cpi_release.true_cpi_value - kalshi_consensus):.2f}")

        # Guardar resultados en CSV
        save_results_to_csv(cpi_releases)

        # Optional: Visualization with matplotlib (uncomment if you have matplotlib installed)
        # import matplotlib.pyplot as plt
        # def plot_results(cpi_releases: Dict[str, CPIRelease]):
        #     tickers = []
        #     cth_preds = []
        #     kalshi_preds = []
        #     true_values = []
        #     for ticker, release in cpi_releases.items():
        #         if release.cth_values is None or release.true_cpi_value is None:
        #             continue
        #         tickers.append(ticker)
        #         cth_preds.append(release.cth_values.cth_consensus_value)
        #         kalshi_preds.append(release.kalshi_consensus())
        #         true_values.append(release.true_cpi_value)
        #     plt.plot(tickers, cth_preds, label="CTH Prediction", marker='o')
        #     plt.plot(tickers, kalshi_preds, label="Kalshi Consensus", marker='s')
        #     plt.plot(tickers, true_values, label="True CPI", marker='^')
        #     plt.xlabel("Event Ticker")
        #     plt.ylabel("CPI Value (%)")
        #     plt.legend()
        #     plt.title("CPI Predictions vs True Values")
        #     plt.savefig("cpi_analysis_plot.png")
        #     plt.close()
        # plot_results(cpi_releases)

    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    try:
        logger.info("Starting script execution")
        run_kalshi_cth_analysis(series_ticker='CPI')
        logger.info("Script execution completed successfully")
    except Exception as e:
        logger.error(f"Script execution failed: {e}", exc_info=True)
        sys.exit(1)