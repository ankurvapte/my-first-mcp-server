"""
Leave Management MCP Server Example (Annual Leave + Historical Dates)

Run:
    uv run leave_management_mcp.py
"""

from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("LeaveManagement", json_response=True)

# ---------------------------------------------------------
# In-memory mock data
# ---------------------------------------------------------
# Now storing **leave_balance** instead of leaves_used
employee_leave_data = {
    # employee_id: {
    #   "leave_balance": int,
    #   "historical_dates": [YYYY-MM-DD, ...]
    # }
    "E001": {
        "leave_balance": 15,   # remaining from total 20
        "historical_dates": [
            "2025-01-10",
            "2025-02-14",
            "2025-03-03",
            "2025-03-04",
            "2025-04-12"
        ]
    },
    "E002": {
        "leave_balance": 18,
        "historical_dates": [
            "2025-02-01",
            "2025-02-11"
        ]
    }
}

total_annual_leave_allocated = 20

# ---------------------------------------------------------
# Tool: Get Annual Leave Balance
# ---------------------------------------------------------
@mcp.tool()
def get_annual_leave_balance(employee_id: str) -> dict:
    """
    Get remaining annual leave + historical dates.
    """
    if employee_id not in employee_leave_data:
        return {"error": "Employee not found"}

    balance = employee_leave_data[employee_id]["leave_balance"]

    return {
        "employee_id": employee_id,
        "leave_balance": balance,
        "historical_dates": employee_leave_data[employee_id]["historical_dates"]
    }

# ---------------------------------------------------------
# Tool: Apply for Annual Leave
# ---------------------------------------------------------
@mcp.tool()
def apply_annual_leave(employee_id: str, days: int, date: str) -> dict:
    """
    Apply for annual leave.
    - days: number of days to deduct
    - date: leave date (YYYY-MM-DD)
    """
    if employee_id not in employee_leave_data:
        employee_leave_data[employee_id] = {
            "leave_balance": total_annual_leave_allocated,
            "historical_dates": []
        }

    balance = employee_leave_data[employee_id]["leave_balance"]

    if days > balance:
        return {
            "status": "rejected",
            "reason": "Not enough annual leave balance",
            "leave_balance": balance
        }

    # Approve leave
    employee_leave_data[employee_id]["leave_balance"] -= days
    employee_leave_data[employee_id]["historical_dates"].append(date)

    return {
        "status": "approved",
        "employee_id": employee_id,
        "days_approved": days,
        "leave_balance": employee_leave_data[employee_id]["leave_balance"],
        "historical_dates": employee_leave_data[employee_id]["historical_dates"]
    }

# ---------------------------------------------------------
# Resource: Employee Summary
# ---------------------------------------------------------
@mcp.resource("employee://{employee_id}")
def employee_summary(employee_id: str) -> str:
    """
    Summary of annual leave for an employee.
    """
    if employee_id not in employee_leave_data:
        return f"Employee {employee_id} not found."

    balance = employee_leave_data[employee_id]["leave_balance"]
    used = total_annual_leave_allocated - balance
    dates = employee_leave_data[employee_id]["historical_dates"]

    return (
        f"Employee ID: {employee_id}\n"
        f"Annual Leave Used: {used}\n"
        f"Annual Leave Remaining: {balance}\n"
        f"Historical Leave Dates: {', '.join(dates) if dates else 'None'}"
    )

# ---------------------------------------------------------
# Run MCP Server
# ---------------------------------------------------------
if __name__ == "__main__":
    mcp.run(transport="streamable-http")
