"""
cli.py — The main file you run from the terminal.

Example commands:
  # Place a market buy order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Place a limit sell order at a specific price
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 2500

  # Place a stop-market order (bonus feature)
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 85000
"""

import typer
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

# Import our custom modules
from bot.client import BinanceClient
from bot.orders import OrderManager, format_order_response
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price
from bot.logging_config import setup_logger

# ── Set up app and tools ──────────────────────────────────────────────────────
app = typer.Typer(help="📈 Binance Futures Testnet Trading Bot")
console = Console()
logger = setup_logger(__name__)


@app.command()
def place_order(
    # ── CLI Arguments (user types these in terminal) ──────────────────────────
    symbol: str = typer.Option(
        ...,                              # "..." means REQUIRED — must be provided
        "--symbol", "-s",
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL"
    ),
    order_type: str = typer.Option(
        ...,
        "--type", "-t",
        help="Order type: MARKET, LIMIT, or STOP_MARKET"
    ),
    quantity: float = typer.Option(
        ...,
        "--quantity", "-q",
        help="Amount to buy or sell (e.g., 0.01 for 0.01 BTC)"
    ),
    price: Optional[float] = typer.Option(
        None,                             # Optional — only needed for LIMIT/STOP_MARKET
        "--price", "-p",
        help="Price (required for LIMIT and STOP_MARKET orders)"
    ),
):
    """
    Place a trading order on Binance Futures Testnet.
    """

    logger.info("=" * 60)
    logger.info("New order request received via CLI")

    # ── STEP 1: Validate all user inputs ─────────────────────────────────────
    console.print("\n[bold cyan]🔍 Validating inputs...[/bold cyan]")

    try:
        symbol     = validate_symbol(symbol)
        side       = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity   = validate_quantity(quantity)
        price      = validate_price(price, order_type)

    except typer.BadParameter as e:
        # Show a clean error message if validation fails
        console.print(f"\n[bold red]❌ Validation Error:[/bold red] {e}")
        logger.error(f"Validation failed: {e}")
        raise typer.Exit(code=1)   # Exit with error code 1 (standard for failures)

    # ── STEP 2: Show the user a summary of what will be ordered ──────────────
    summary_table = Table(title="📋 Order Request Summary", show_header=False, border_style="cyan")
    summary_table.add_column("Field", style="bold white")
    summary_table.add_column("Value", style="yellow")

    summary_table.add_row("Symbol",     symbol)
    summary_table.add_row("Side",       side)
    summary_table.add_row("Order Type", order_type)
    summary_table.add_row("Quantity",   str(quantity))
    summary_table.add_row("Price",      str(price) if price else "Market Price")

    console.print()
    console.print(summary_table)

    # Ask user to confirm before placing the order
    confirmed = typer.confirm("\n⚠️  Confirm order placement?")
    if not confirmed:
        console.print("[yellow]Order cancelled by user.[/yellow]")
        logger.info("Order cancelled by user before placement.")
        raise typer.Exit()

    # ── STEP 3: Connect to Binance and place the order ────────────────────────
    console.print("\n[bold cyan]🔗 Connecting to Binance Testnet...[/bold cyan]")

    try:
        # Create client (reads from .env automatically)
        binance_client = BinanceClient()
        manager = OrderManager(binance_client)  # pass binance_client directly, no get_client needed

        console.print(f"[bold cyan]📤 Placing {order_type} {side} order...[/bold cyan]")

        raw_response = manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=price if order_type == "STOP_MARKET" else None,
        )

        # ── STEP 4: Display the response in a nice table ──────────────────────
        formatted = format_order_response(raw_response)

        result_table = Table(title="✅ Order Response", show_header=False, border_style="green")
        result_table.add_column("Field", style="bold white")
        result_table.add_column("Value", style="green")

        for field, value in formatted.items():
            result_table.add_row(field, str(value))

        console.print()
        console.print(result_table)

        # ── STEP 5: Print success message ─────────────────────────────────────
        console.print(Panel(
            f"[bold green]✅ Order placed successfully![/bold green]\n"
            f"Order ID: [yellow]{formatted['Order ID']}[/yellow] | "
            f"Status: [yellow]{formatted['Status']}[/yellow]",
            border_style="green"
        ))

        logger.info(f"Order completed successfully. ID={formatted['Order ID']} STATUS={formatted['Status']}")

    except EnvironmentError as e:
        # API keys missing from .env
        console.print(f"\n[bold red]❌ Configuration Error:[/bold red] {e}")
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(code=1)

    except Exception as e:
        # Any Binance API error or network failure
        console.print(f"\n[bold red]❌ Order Failed:[/bold red] {str(e)}")
        console.print("[dim]Check the log file in /logs for full details.[/dim]")
        logger.error(f"Order failed with exception: {str(e)}")
        raise typer.Exit(code=1)


# ── This makes the file runnable with: python cli.py ─────────────────────────
if __name__ == "__main__":
    app()