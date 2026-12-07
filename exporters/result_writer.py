from abc import ABC, abstractmethod

from analysis.analysis_result import AnalysisResult

class ResultWriter(ABC):
    @abstractmethod
    def write(self, result: AnalysisResult) -> None:
        pass