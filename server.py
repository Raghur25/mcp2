from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Currency Server")

RATES = {"USD": 1, "EUR": 0.9, "INR": 83}


# ---- TOOL 1 ----
@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Converts an amount from one currency to another. Supports USD, EUR, INR."""
    amount_in_usd = amount / RATES[from_currency]
    converted_amount = amount_in_usd * RATES[to_currency]
    return f"{amount} {from_currency} = {converted_amount:.2f} {to_currency}"


# ---- TOOL 2 ----
@mcp.tool()
def get_exchange_rate(currency: str) -> str:
    """Returns how many units of the given currency equal 1 USD. Supports USD, EUR, INR."""
    rate = RATES[currency]
    return f"1 USD = {rate} {currency}"


# ---- RESOURCE ----
@mcp.resource("rates://current")
def current_rates() -> str:
    """The current exchange rates table, relative to USD."""
    return "\n".join(f"{k}: {v}" for k, v in RATES.items())


# ---- PROMPT ----
@mcp.prompt()
def currency_report(base_currency: str) -> str:
    """Generates a prompt asking for a full conversion report from a base currency."""
    return (
        f"Using the convert_currency tool, convert 100 {base_currency} into every "
        f"other supported currency, and present the results as a table."
    )


if __name__ == "__main__":
    mcp.run()  # stdio