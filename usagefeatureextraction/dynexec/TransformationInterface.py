import abc
from noisy_speech_eval import Session


class TransformationInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (hasattr(subclass, 'execute') and
                callable(subclass.execute) or
                NotImplemented)

    @abc.abstractmethod
    def execute(self, text: str, config: {}, pipeline=None) -> Session:
        """
        Execute the transformation on the input text object considering the provided config and output a
        new transformed text
        :param text: Input text
        :param config: Contextual config values
        :param pipeline: Pipeline to apply for NLP transformation
        :return: A new text object
        """
        raise NotImplementedError
