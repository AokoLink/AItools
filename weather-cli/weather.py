#!/usr/bin/env python3
"""
Weather CLI - A command-line weather application.

This CLI tool fetches and displays weather information from various APIs.
Features include current weather, forecasts, and historical data.

Usage:
    python weather.py current "New York"
    python weather.py forecast "London" --days 7
"""

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional
import urllib.request
import urllib.error


class TemperatureUnit(Enum):
    """Temperature units."""
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"
    KELVIN = "kelvin"


@dataclass
class WeatherCondition:
    """Represents weather conditions."""
    temperature: float
    feels_like: float
    humidity: float
    pressure: float
    wind_speed: float
    wind_direction: float
    description: str
    icon: str
    visibility: Optional[float] = None
    uv_index: Optional[float] = None


@dataclass
class WeatherData:
    """Complete weather data."""
    location: str
    timestamp: datetime
    current: WeatherCondition
    forecast: List[WeatherCondition]
    units: TemperatureUnit


class WeatherProvider(ABC):
    """Abstract base class for weather data providers."""

    @abstractmethod
    def get_current_weather(self, location: str) -> WeatherData:
        """Get current weather for a location."""
        pass

    @abstractmethod
    def get_forecast(self, location: str, days: int) -> WeatherData:
        """Get weather forecast for a location."""
        pass


class MockWeatherProvider(WeatherProvider):
    """Mock weather provider for demonstration."""

    def __init__(self, unit: TemperatureUnit = TemperatureUnit.CELSIUS):
        self.unit = unit

    def _celsius_to_unit(self, celsius: float) -> float:
        """Convert Celsius to target unit."""
        if self.unit == TemperatureUnit.CELSIUS:
            return celsius
        elif self.unit == TemperatureUnit.FAHRENHEIT:
            return celsius * 9 / 5 + 32
        else:  # KELVIN
            return celsius + 273.15

    def get_current_weather(self, location: str) -> WeatherData:
        """Get mock current weather."""
        import random
        temp = random.uniform(10, 30)
        conditions = ["Sunny", "Cloudy", "Partly Cloudy", "Rainy", "Overcast"]
        icons = ["☀️", "☁️", "⛅", "🌧️", "☁️"]
        idx = random.randint(0, len(conditions) - 1)

        current = WeatherCondition(
            temperature=self._celsius_to_unit(temp),
            feels_like=self._celsius_to_unit(temp + random.uniform(-2, 2)),
            humidity=random.uniform(40, 80),
            pressure=random.uniform(1000, 1030),
            wind_speed=random.uniform(0, 20),
            wind_direction=random.uniform(0, 360),
            description=conditions[idx],
            icon=icons[idx],
            visibility=random.uniform(5, 15),
            uv_index=random.uniform(0, 10)
        )

        return WeatherData(
            location=location,
            timestamp=datetime.now(),
            current=current,
            forecast=[],
            units=self.unit
        )

    def get_forecast(self, location: str, days: int) -> WeatherData:
        """Get mock forecast."""
        data = self.get_current_weather(location)
        import random

        for day in range(1, days + 1):
            temp = random.uniform(10, 30)
            conditions = ["Sunny", "Cloudy", "Partly Cloudy", "Rainy"]
            icons = ["☀️", "☁️", "⛅", "🌧️"]
            idx = random.randint(0, len(conditions) - 1)

            forecast = WeatherCondition(
                temperature=self._celsius_to_unit(temp),
                feels_like=self._celsius_to_unit(temp),
                humidity=random.uniform(40, 80),
                pressure=random.uniform(1000, 1030),
                wind_speed=random.uniform(0, 20),
                wind_direction=random.uniform(0, 360),
                description=conditions[idx],
                icon=icons[idx]
            )
            data.forecast.append(forecast)

        return data


class WeatherCLI:
    """Command-line interface for the Weather application."""

    def __init__(self):
        """Initialize the CLI."""
        self.parser = self._create_parser()

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser."""
        parser = argparse.ArgumentParser(
            description="Weather CLI - Get weather information",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s current "New York"
  %(prog)s current "London" --unit fahrenheit
  %(prog)s forecast "Tokyo" --days 7
            """
        )

        subparsers = parser.add_subparsers(title="Commands", dest="command")

        # Current weather command
        current_parser = subparsers.add_parser("current", help="Get current weather")
        current_parser.add_argument("location", help="Location name")
        current_parser.add_argument(
            "--unit", "-u",
            choices=["celsius", "fahrenheit", "kelvin"],
            default="celsius",
            help="Temperature unit (default: celsius)"
        )

        # Forecast command
        forecast_parser = subparsers.add_parser("forecast", help="Get weather forecast")
        forecast_parser.add_argument("location", help="Location name")
        forecast_parser.add_argument(
            "--days", "-d",
            type=int,
            default=5,
            help="Number of days (default: 5)"
        )
        forecast_parser.add_argument(
            "--unit", "-u",
            choices=["celsius", "fahrenheit", "kelvin"],
            default="celsius",
            help="Temperature unit (default: celsius)"
        )

        return parser

    def _format_temp(self, temp: float, unit: TemperatureUnit) -> str:
        """Format temperature with unit."""
        symbols = {
            TemperatureUnit.CELSIUS: "°C",
            TemperatureUnit.FAHRENHEIT: "°F",
            TemperatureUnit.KELVIN: "K"
        }
        return f"{temp:.1f}{symbols[unit]}"

    def _print_current_weather(self, data: WeatherData) -> None:
        """Print current weather."""
        current = data.current
        print(f"\n🌍 Weather for {data.location}")
        print("-" * 50)
        print(f"{current.icon}  {current.description}")
        print()
        print(f"Temperature:   {self._format_temp(current.temperature, data.units)}")
        print(f"Feels like:    {self._format_temp(current.feels_like, data.units)}")
        print(f"Humidity:      {current.humidity:.0f}%")
        print(f"Pressure:      {current.pressure:.0f} hPa")
        print(f"Wind:          {current.wind_speed:.1f} m/s, {current.wind_direction:.0f}°")
        if current.visibility:
            print(f"Visibility:    {current.visibility:.1f} km")
        if current.uv_index:
            print(f"UV Index:      {current.uv_index:.1f}")
        print()

    def _print_forecast(self, data: WeatherData) -> None:
        """Print weather forecast."""
        print(f"\n🌍 {len(data.forecast)}-Day Forecast for {data.location}")
        print("-" * 70)
        print(f"{'Date':<12} {'Weather':<15} {'Temp':<12} {'Humidity':<10} {'Wind':<10}")
        print("-" * 70)

        for i, forecast in enumerate(data.forecast):
            date = (datetime.now() + timedelta(days=i + 1)).strftime("%Y-%m-%d")
            temp_str = self._format_temp(forecast.temperature, data.units)
            print(f"{date:<12} {forecast.icon} {forecast.description:<12} "
                  f"{temp_str:<12} {forecast.humidity:.0f}%{'':<3} {forecast.wind_speed:.1f} m/s")
        print()

    def run(self, args: Optional[List[str]] = None) -> int:
        """
        Run the CLI with the given arguments.

        Args:
            args: Command-line arguments. If None, uses sys.argv[1:].

        Returns:
            Exit code (0 for success, 1 for error).
        """
        parsed_args = self.parser.parse_args(args)

        if not parsed_args.command:
            self.parser.print_help()
            return 1

        try:
            unit = TemperatureUnit(parsed_args.unit)
            provider = MockWeatherProvider(unit=unit)

            if parsed_args.command == "current":
                weather_data = provider.get_current_weather(parsed_args.location)
                self._print_current_weather(weather_data)
                return 0

            elif parsed_args.command == "forecast":
                weather_data = provider.get_forecast(parsed_args.location, parsed_args.days)
                self._print_current_weather(weather_data)
                self._print_forecast(weather_data)
                return 0

            else:
                print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
                return 1

        except KeyboardInterrupt:
            print("\nOperation cancelled by user", file=sys.stderr)
            return 130
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code.
    """
    cli = WeatherCLI()
    return cli.run()


if __name__ == "__main__":
    sys.exit(main())
