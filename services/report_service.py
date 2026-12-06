import logging
from pathlib import Path
from typing import List

from analysis.analysis_result import AnalysisResult
from services.result_writer import ResultWriter

logger = logging.getLogger(__name__)


class ReportService:
    def __init__(self, writers: List[ResultWriter]) -> None:
        self._writers = writers

    def export(self, result: AnalysisResult) -> List[Path]:
        paths = []
        for writer in self._writers:
            path = writer.write(result)
            if path is not None:
                paths.append(path)
        return paths