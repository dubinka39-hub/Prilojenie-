from math import ceil
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

app = FastAPI(
    title="Экономический калькулятор",
    description="Расчёт выручки, затрат, прибыли, рентабельности и точки безубыточности.",
    version="1.0.0",
)

BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


class BusinessData(BaseModel):
    """Исходные данные для анализа одного вида продукции."""

    unit_price: float = Field(gt=0, description="Цена одной единицы продукции")
    quantity: int = Field(gt=0, description="Количество произведённых/проданных единиц")
    variable_cost_per_unit: float = Field(ge=0, description="Переменные затраты на единицу")
    fixed_costs: float = Field(ge=0, description="Постоянные затраты за период")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Открывает простую страницу приложения."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health_check():
    """Проверка доступности сервиса."""
    return {"status": "ok", "message": "Сервис работает"}


@app.post("/api/analyze")
def analyze(data: BusinessData):
    """Выполняет основные экономические расчёты."""
    revenue = data.unit_price * data.quantity
    variable_costs = data.variable_cost_per_unit * data.quantity
    total_costs = variable_costs + data.fixed_costs
    profit = revenue - total_costs

    # Рентабельность продаж показывает долю прибыли в выручке.
    profitability = (profit / revenue * 100) if revenue else 0

    # Точка безубыточности существует, если цена выше переменных затрат.
    contribution = data.unit_price - data.variable_cost_per_unit
    if contribution > 0:
        break_even_units = ceil(data.fixed_costs / contribution)
        break_even_possible = True
    else:
        break_even_units = None
        break_even_possible = False

    return {
        "revenue": round(revenue, 2),
        "variable_costs": round(variable_costs, 2),
        "fixed_costs": round(data.fixed_costs, 2),
        "total_costs": round(total_costs, 2),
        "profit": round(profit, 2),
        "profitability_percent": round(profitability, 2),
        "break_even_units": break_even_units,
        "break_even_possible": break_even_possible,
        "financial_result": "Прибыль" if profit > 0 else ("Убыток" if profit < 0 else "Безубыточность"),
    }
