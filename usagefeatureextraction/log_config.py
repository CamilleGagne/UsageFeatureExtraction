import logging
from colorama import Fore, Style

# Set Stanza logger to Warning only
logging.getLogger("stanza").setLevel(logging.WARNING)


class ColoredFormatter(logging.Formatter):
    COLORS = {
        "DEBUG": Fore.BLUE,
        "INFO": Fore.GREEN,
        "WARNING": Fore.YELLOW,
        "ERROR": Fore.RED,
        "CRITICAL": Fore.MAGENTA
    }

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, "")
        reset = Style.RESET_ALL
        return f"{log_color}{super().format(record)}{reset}"


# Set UFE logger to Info
def setup_logger():
    logger = logging.getLogger(__name__)

    if not logger.hasHandlers():
        logger.setLevel(logging.INFO)

        # Create console handler
        console_handler = logging.StreamHandler()
        format = ColoredFormatter("%(asctime)s - %(levelname)s - %(message)s")
        console_handler.setFormatter(format)
        logger.addHandler(console_handler)

    return logger
