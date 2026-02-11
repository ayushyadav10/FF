from langchain.tools import tool
from datetime import datetime
from zoneinfo import ZoneInfo

@tool
def get_current_datetime()-> str:
    """
    A tool for getting the current BST time

    Returns:
        It reutrns a string: The current BST time in %Y-%m-%d %H:%M:%S format in string
    """
    
    current_time = datetime.now(tz=ZoneInfo('Europe/London'))
    return current_time.strftime("%Y-%m-%d %H:%M:%S")
    