from prometheus_client import Counter, Histogram

##total number of invnetory functions attempted to run
inventoryFunctions = Counter(
    "inventory_functions_total",
    "Total Inventory functions attempted",
    ["functions"]
)

##how many functions have failed
functionFails = Counter(
    "function_fails_total",
    "Total failed functions",
    ["functions", "reason"]
)

errors = Counter(
    "function_error_total",
    "Total errors in inventory",
    ["functions"]
)

duration = Histogram(
    "function_duration",
    "Duration of functions",
    ["functions"]
)
