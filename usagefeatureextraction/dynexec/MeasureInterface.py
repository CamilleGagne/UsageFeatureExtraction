import abc


class MeasureInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (hasattr(subclass, 'calculate') and
                callable(subclass.calculate) or
                NotImplemented)

    @abc.abstractmethod
    def calculate(self, text: str, config: {}) -> {}:
        """

        :param text:
        :param config:
        :return:
        """
        raise NotImplementedError
