"""Risk management utilities."""

from .config import Config


class RiskManager:
    """Enforce position-size limits and compute stop/take-profit levels.

    Args:
        config: Bot configuration object.
    """

    def __init__(self, config: Config) -> None:
        self.config = config

    def position_size(self, capital: float, price: float) -> int:
        """Compute the number of shares to buy given available *capital*.

        The position is capped at ``config.max_position_pct`` of *capital*.

        Args:
            capital: Available cash in USD.
            price: Current share price.

        Returns:
            Integer number of shares to purchase (may be 0 if price > capital).
        """
        if price <= 0:
            raise ValueError("price must be positive")
        max_value = capital * self.config.max_position_pct
        return int(max_value / price)

    def stop_loss_price(self, entry_price: float) -> float:
        """Return the stop-loss price for a long position.

        Args:
            entry_price: Price at which the position was opened.

        Returns:
            Price level at which the stop-loss should trigger.
        """
        return entry_price * (1 - self.config.stop_loss_pct)

    def take_profit_price(self, entry_price: float) -> float:
        """Return the take-profit price for a long position.

        Args:
            entry_price: Price at which the position was opened.

        Returns:
            Price level at which the take-profit should trigger.
            Returns ``float('inf')`` when ``take_profit_pct`` is 0.
        """
        if self.config.take_profit_pct == 0:
            return float("inf")
        return entry_price * (1 + self.config.take_profit_pct)

    def should_stop_loss(self, entry_price: float, current_price: float) -> bool:
        """Return *True* if *current_price* breaches the stop-loss level.

        Args:
            entry_price: Entry price of the position.
            current_price: Latest market price.
        """
        return current_price <= self.stop_loss_price(entry_price)

    def should_take_profit(self, entry_price: float, current_price: float) -> bool:
        """Return *True* if *current_price* reaches the take-profit level.

        Args:
            entry_price: Entry price of the position.
            current_price: Latest market price.
        """
        return current_price >= self.take_profit_price(entry_price)
