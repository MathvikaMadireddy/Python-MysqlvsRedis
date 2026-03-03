from colorama import Fore, Style
import datetime

def log_request(endpoint, method):
    time = datetime.datetime.now().strftime("%H:%M:%S")

    print(
        Fore.CYAN +
        f"[{time}] {method} request received at {endpoint}" +
        Style.RESET_ALL
    )