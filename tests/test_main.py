"""Integration tests for the CLI entrypoint."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from main import build_parser, cmd_analyse, cmd_plot


class TestCLIAnalyse:
    def test_analyse_synthetic(self, capsys: pytest.CaptureFixture[str]) -> None:
        parser = build_parser()
        args = parser.parse_args(["analyse", "--dmas", "20"])
        cmd_analyse(args)
        out = capsys.readouterr().out
        assert "Treatment period" in out
        assert "Revenue summary" in out

    def test_analyse_with_csv(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        csv = tmp_path / "ebay.csv"
        csv.write_text(
            textwrap.dedent("""\
                date,dma,isTreatmentPeriod,isTreatmentGroup,revenue
                01/01/2012,501,0,1,12000.0
                01/01/2012,502,0,0,11500.0
                06/01/2012,501,1,1,11000.0
                06/01/2012,502,1,0,11600.0
            """)
        )
        parser = build_parser()
        args = parser.parse_args(["analyse", "--data", str(csv)])
        cmd_analyse(args)
        out = capsys.readouterr().out
        assert "Treatment period" in out


class TestCLIPlot:
    def test_plot_creates_files(self, tmp_path: Path) -> None:
        parser = build_parser()
        args = parser.parse_args(["plot", "--output", str(tmp_path)])
        cmd_plot(args)
        assert (tmp_path / "revenue_over_time.png").exists()
        assert (tmp_path / "revenue_treatment_shaded.png").exists()
        assert (tmp_path / "mean_revenue_bar.png").exists()
