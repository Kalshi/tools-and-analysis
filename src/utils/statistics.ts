export function calculateAverage(values: number[]): number {
  if (values.length === 0) {
    throw new Error('Values array cannot be empty');
  }
  const sum = values.reduce((acc, val) => acc + val, 0);
  return sum / values.length;
}
