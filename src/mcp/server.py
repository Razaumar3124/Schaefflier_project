from fastmcp import FastMCP
from src.core.solution_service import get_solution_options_from_html

mcp = FastMCP(name="SolutionSuggestionServer")

@mcp.tool(description="",name="")
def get_solution_options(html: str):
    # print("Hello")
    return get_solution_options_from_html(html)


if __name__ == "__main__":
    mcp.run()
