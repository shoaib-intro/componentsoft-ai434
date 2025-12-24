from typing import List
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather")

@mcp.tool()
async def get_weather(location: str) -> str:
    """Get weather for location."""
    return """Here's a detailed weather forecast for New York City over the next 7 days:
- **Temperature:** The temperature will range from a low of 20.5°C to a high of 37.8°C. Expect the highest temperatures to reach around 37.8°C.
- **Snowfall:** There is no snowfall expected during this period, with all values at 0.00 cm.
- **Rainfall:** Rainfall is minimal, with a few instances recorded, such as 0.10 mm on one occasion and 0.20 mm on another.
- **Showers:** Showers are more frequent, with values reaching up to 3.30 mm at certain times.
- **Weather Conditions:** The weather will vary, with conditions ranging from clear skies to cloudy, and some instances of rain and showers.
- **Snow Depth:** There is no snow depth recorded, with all values at 0.00 m.
- **Freezing Level Height:** The freezing level height varies, ranging from 4330 m to 5750 m.
- **Visibility:** Visibility ranges from as low as 3920 m to as high as 57500 m, with some fluctuations throughout the period.
Overall, you can expect warm temperatures with occasional showers, minimal rain, no snowfall, and varying visibility levels."""

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
