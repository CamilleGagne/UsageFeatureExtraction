import abc
from noisy_speech_eval import Session


class SourceReaderInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (hasattr(subclass, 'read') and
                callable(subclass.read) or
                NotImplemented)

    @abc.abstractmethod
    def read(self, path: str, config: {}) -> Session:
        """

        :param path: Source file path
        :param config:
        :return: File context
        """
        raise NotImplementedError
