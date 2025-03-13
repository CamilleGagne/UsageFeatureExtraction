import logging

# Set Stanza logger to Warning only
logging.getLogger("stanza").setLevel(logging.WARNING)


# Set UFE logger to Info
def setup_logger():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    return logger
