function interval(report, end) {
  return report.slice(0, 5) + " – " + end.slice(0, 5);
}
module.exports = { interval };
