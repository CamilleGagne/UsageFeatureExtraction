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
def setup_logger(log_file="app.log"):
    logger = logging.getLogger(__name__)

    if not logger.hasHandlers():
        logger.setLevel(logging.INFO)

        # Create console handler
        console_handler = logging.StreamHandler()
        format = ColoredFormatter("%(asctime)s - %(levelname)s - %(message)s")
        console_handler.setFormatter(format)

        file_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
        file_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        file_handler.setFormatter(file_formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger
