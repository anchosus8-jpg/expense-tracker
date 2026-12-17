from io import StringIO

from inventory_app.cli import run_cli
from inventory_app.service import InventoryService
from tests.helpers import MemoryInventoryRepository


def test_cli_dispatches_add_and_list_actions() -> None:
    service = InventoryService(MemoryInventoryRepository())
    answers = iter(["2", "A-1", "Box", "4", "2", "1", "0"])
    output = StringIO()

    run_cli(service, input_fn=lambda _prompt: next(answers), output=output)

    assert "Товар добавлен." in output.getvalue()
    assert "A-1 | Box | 4 | 2" in output.getvalue()


def test_cli_reports_invalid_numeric_input() -> None:
    service = InventoryService(MemoryInventoryRepository())
    answers = iter(["2", "A-1", "Box", "not-a-number", "0"])
    output = StringIO()

    run_cli(service, input_fn=lambda _prompt: next(answers), output=output)

    assert "Ошибка:" in output.getvalue()
