import abc
from typing import Union
from noisy_speech_eval import Session
from stanza import Document


class TransformationInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (hasattr(subclass, 'execute') and
                callable(subclass.execute) or
                NotImplemented)

    @abc.abstractmethod
    def execute(self, text: str, config: {}, corrections: bool) -> Union[Document, Session]:
        """
        Execute the transformation on the input text object considering the provided config and output a
        new transformed text
        :param text: Input text
        :param config: Contextual config values
        :param corrections: Boolean indicating if corrections should be applied. Default value is True.
        :return: A new text object
        """
        raise NotImplementedError
