from pathlib import Path
from typing import Mapping, Optional, Union

# SECURITY FIX: Explicitly imported the generated package to prevent runtime construction failures.
import kalshi_python
import yaml


class AuthedApiInstance(kalshi_python.ApiInstance):
    """Authenticated Kalshi API client used by the analysis notebooks."""

    def __init__(self, credentials_path: Optional[Union[Path, str]] = None) -> None:
        config = kalshi_python.Configuration()
        # SECURITY FIX: Resolved the default credential file relative to the module 
        # instead of relying on an unchecked relative path.
        path = Path(credentials_path) if credentials_path else Path(__file__).resolve().parent / "credentials.yaml"

        try:
            # QUALITY FIX: Used a context manager to ensure files are properly closed.
            # SECURITY FIX: Used yaml.safe_load to prevent arbitrary code execution from untrusted YAML.
            with path.open("r", encoding="utf-8") as credentials_file:
                credentials = yaml.safe_load(credentials_file)
        except FileNotFoundError as exc:
            raise FileNotFoundError(
                f"Credentials file not found at {path}. See README.md for the expected format."
            ) from exc
        except OSError as exc:
            raise OSError(f"Unable to read the credentials file at {path}.") from exc
        except yaml.YAMLError as exc:
            raise ValueError(f"Credentials file at {path} is not valid YAML.") from exc

        # SECURITY FIX: Validated YAML shape and strictly checked required fields.
        if not isinstance(credentials, Mapping):
            raise ValueError(f"Credentials file at {path} must contain a YAML mapping.")

        username = credentials.get("username")
        password = credentials.get("password")
        if not isinstance(username, str) or not username.strip():
            raise ValueError("The credentials file must contain a non-empty username.")
        if not isinstance(password, str) or not password:
            raise ValueError("The credentials file must contain a non-empty password.")

        super().__init__(configuration=config)
        login_response = self.login(
            kalshi_python.LoginRequest(email=username, password=password)
        )
        
        # SECURITY FIX: Explicitly verified that login successfully returned an API token.
        token = getattr(login_response, "token", None)
        if not isinstance(token, str) or not token:
            raise RuntimeError("Kalshi login did not return an API token.")
        self.set_api_token(token)