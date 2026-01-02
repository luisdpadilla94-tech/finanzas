from dataclasses import dataclass, field
from typing import List, Tuple
import re


Command = str


def classify_spending(text: str) -> Tuple[str, str]:
    lowered = text.lower()
    emotional_keywords = ["antojo", "capricho", "gusto", "placer", "regalo", "impulso", "craving"]
    necessary_keywords = ["renta", "alquiler", "arriendo", "luz", "agua", "internet", "super", "supermercado", "comida", "transporte", "colegio", "medicina", "salud"]

    for word in emotional_keywords:
        if word in lowered:
            return "emocional", "Suena a un gusto que elegiste para sentirte bien."

    for word in necessary_keywords:
        if word in lowered:
            return "necesario", "Es algo ligado a tus necesidades básicas."

    return "prescindible", "Podrías reducirlo sin afectar lo esencial."


def parse_expenses(text: str) -> List[Tuple[str, float]]:
    pattern = re.compile(r"([A-Za-zÁÉÍÓÚáéíóúñÑ ]+)[:\-]?\s*\$?\s*([0-9]+(?:[.,][0-9]+)?)")
    matches = pattern.findall(text)
    expenses: List[Tuple[str, float]] = []
    for name, amount in matches:
        clean_amount = float(amount.replace(",", "."))
        expenses.append((name.strip(), clean_amount))
    return expenses


def detect_leak(expenses: List[Tuple[str, float]]) -> str:
    if not expenses:
        return ""
    largest = max(expenses, key=lambda item: item[1])
    return f"Tu mayor fuga semanal parece ser '{largest[0]}' con ~${largest[1]:.2f}."


def format_money(amount: float) -> str:
    return f"${amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@dataclass
class PersonalFinanceTutor:
    state: str = "WELCOME"
    weekly_expenses: List[Tuple[str, float]] = field(default_factory=list)
    income: float = 0.0
    fixed_costs: float = 0.0
    variable_costs: float = 0.0
    debts: float = 0.0
    objectives: List[str] = field(default_factory=list)
    pep_step: int = 0

    def initial_message(self) -> str:
        return (
            "👋 Hola, soy tu Tutor IA de Finanzas Personales 💰\n"
            "Te ayudaré a mejorar tu dinero y a crear tu PEP en pocos minutos.\n"
            "👉 Escribe INICIAR para comenzar."
        )

    def handle_message(self, message: Command) -> str:
        msg = message.strip()
        lower_msg = msg.lower()

        if lower_msg == "reiniciar":
            self.__init__()
            return self.initial_message()

        if lower_msg == "menu":
            return "Usa: INICIAR, CONTINUAR, PEP o REINICIAR."

        if self.state == "WELCOME":
            return self._handle_welcome(lower_msg)
        if self.state == "MOD1_ASK":
            return self._handle_mod1_response(msg)
        if self.state == "AWAIT_CONTINUE_1":
            return self._await_continue(next_state="MOD2_INTRO", lower_msg=lower_msg)
        if self.state == "MOD2_INTRO":
            return self._handle_mod2_intro()
        if self.state == "MOD2_FEEDBACK":
            return self._handle_mod2_feedback(lower_msg)
        if self.state == "AWAIT_CONTINUE_2":
            return self._await_continue(next_state="MOD3_ASK", lower_msg=lower_msg)
        if self.state == "MOD3_ASK":
            return self._handle_mod3(msg)
        if self.state == "AWAIT_PEP":
            return self._await_pep(lower_msg)
        if self.state == "AWAIT_CONTINUE_PEP":
            return self._await_continue(next_state="PEP_OBJECTIVES", lower_msg=lower_msg)
        if self.state == "PEP_ANALYSIS":
            return self._handle_pep_analysis(msg)
        if self.state == "PEP_OBJECTIVES":
            return self._handle_objectives(msg)
        if self.state == "PEP_PLAN_CONFIRM":
            return self._handle_plan_confirmation(lower_msg)
        if self.state == "CLOSURE":
            return "Puedes REINICIAR si quieres hacerlo de nuevo."

        return "Te leo. Usa INICIAR para empezar o REINICIAR para volver al inicio."

    def _handle_welcome(self, lower_msg: str) -> str:
        if lower_msg == "iniciar":
            self.state = "MOD1_ASK"
            return (
                "Paradoja del valor: el agua es vital y barata; un diamante es menos útil y caro.\n"
                "Lo necesario no siempre es lo más costoso.\n"
                "🤔 Dime un gasto reciente que hiciste por gusto y no por necesidad."
            )
        return self.initial_message()

    def _handle_mod1_response(self, msg: str) -> str:
        category, detail = classify_spending(msg)
        self.state = "AWAIT_CONTINUE_1"
        recommendation = {
            "emocional": "Ponle un tope mensual a los antojos (ej. $20).",
            "necesario": "Busca ofertas o versiones básicas para ahorrar.",
            "prescindible": "Reduce la frecuencia a la mitad esta semana.",
        }.get(category, "Manténlo bajo control con un límite pequeño.")

        return (
            f"Clasificación: {category}. {detail}\n"
            f"Tip: {recommendation}\n"
            "Escribe CONTINUAR para seguir."
        )

    def _await_continue(self, next_state: str, lower_msg: str) -> str:
        if lower_msg == "continuar":
            self.state = next_state
            if next_state == "MOD2_INTRO":
                return self._handle_mod2_intro()
            if next_state == "MOD3_ASK":
                return self._prompt_mod3()
            if next_state == "PEP_OBJECTIVES":
                return self._prompt_objective("corto")
            if next_state == "CLOSURE":
                return self._handle_closure()
        return "Cuando quieras, escribe CONTINUAR."

    def _handle_mod2_intro(self) -> str:
        self.state = "MOD2_FEEDBACK"
        return (
            "Economía personal: cómo decides usar tu dinero. Administración: organizar ingresos y gastos.\n"
            "Finanzas personales: decisiones para lograr metas.\n"
            "📝 ¿Llevas control de tus gastos? A) Sí B) No C) A veces"
        )

    def _handle_mod2_feedback(self, lower_msg: str) -> str:
        response_map = {
            "a": "¡Genial! Revisa cada semana para ajustar.",
            "b": "Empieza con una nota simple en el celular, 3 días seguidos.",
            "c": "Hazlo diario por 7 días para formar el hábito.",
        }
        feedback = response_map.get(lower_msg[:1], "Elige A, B o C para guiarte mejor.")
        if lower_msg[:1] in response_map:
            self.state = "AWAIT_CONTINUE_2"
            return f"{feedback}\nLo vas a lograr.\nEscribe CONTINUAR para avanzar."
        return f"{feedback}\nTe leo.\nSolo responde A, B o C."

    def _prompt_mod3(self) -> str:
        self.state = "MOD3_ASK"
        return "✍️ Escribe 3 gastos que hagas cada semana con su monto aproximado."

    def _handle_mod3(self, msg: str) -> str:
        expenses = parse_expenses(msg)
        if not expenses:
            return "No pude leer montos. Intenta: café 5, transporte 10, apps 7."

        self.weekly_expenses = expenses[:3]
        monthly = sum(amount for _, amount in self.weekly_expenses) * 4.3
        leak = detect_leak(self.weekly_expenses)
        suggestions = self._suggest_savings()
        self.state = "AWAIT_PEP"

        lines = [
            f"Gastos leídos: {', '.join(f'{n} ${a:.2f}' for n, a in self.weekly_expenses)}.",
            f"Estimas ~{format_money(monthly)} al mes. {leak}",
            f"Ahorro propuesto: {suggestions} | Escribe PEP para crear tu plan personal."
        ]
        return "\n".join(lines)

    def _suggest_savings(self) -> str:
        prescindible_total = sum(amount for name, amount in self.weekly_expenses if classify_spending(name)[0] != "necesario")
        small_saving = max(prescindible_total * 0.2, 5)
        return f"apartemos {format_money(small_saving)} por semana en una billetera digital."

    def _await_pep(self, lower_msg: str) -> str:
        if lower_msg == "pep":
            self.state = "PEP_ANALYSIS"
            self.pep_step = 1
            return "Paso 1/4: ¿Ingreso mensual aproximado?"
        return "Escribe PEP para seguir con tu plan."

    def _handle_pep_analysis(self, msg: str) -> str:
        value = self._safe_number(msg)
        if value is None:
            return "Escribe un número aproximado (ej. 1200)."

        if self.pep_step == 1:
            self.income = value
            self.pep_step = 2
            return "Anotado. ¿Gastos fijos mensuales?"
        if self.pep_step == 2:
            self.fixed_costs = value
            self.pep_step = 3
            return "Gracias. ¿Gastos variables mensuales?"
        if self.pep_step == 3:
            self.variable_costs = value
            self.pep_step = 4
            return "Entendido. ¿Deudas mensuales (cuota)? Si no, escribe 0."

        self.debts = value
        self.state = "AWAIT_CONTINUE_PEP"
        balance = self.income - (self.fixed_costs + self.variable_costs + self.debts)
        status = "superávit" if balance >= 0 else "déficit"
        return (
            f"Resumen: ingreso {format_money(self.income)}, gastos {format_money(self.fixed_costs + self.variable_costs)}, deudas {format_money(self.debts)}.\n"
            f"Tienes {status} de {format_money(abs(balance))}.\n"
            "Ahora definamos metas. Escribe CONTINUAR para seguir."
        )

    def _prompt_objective(self, horizon: str) -> str:
        return f"Objetivo a {horizon} plazo (breve y concreto)."

    def _handle_objectives(self, msg: str) -> str:
        cleaned = msg.strip()
        if not cleaned:
            return "Escribe un objetivo claro y corto."

        self.objectives.append(cleaned)
        if len(self.objectives) == 1:
            return self._prompt_objective("mediano")
        if len(self.objectives) == 2:
            return self._prompt_objective("largo")

        self.state = "PEP_PLAN_CONFIRM"
        plan = self._build_plan()
        return (
            f"Plan listo: {plan}\n"
            "¿Listo para implementarlo? Escribe CONTINUAR."
        )

    def _build_plan(self) -> str:
        weekly_actions = "Ahorra %s semanal y registra 3 gastos al día." % format_money(max(5, 0.05 * self.income))
        monthly_actions = "Revisa suscripciones y baja 1 gasto variable." \
            "" if self.variable_costs == 0 else "Revisa suscripciones, baja 1 gasto variable y paga deuda extra $%.2f." % min(0.05 * self.income, self.debts or 0)
        indicators = "Indicadores: ahorro mensual, % de deuda pagada, días con registro." \
            "" if self.debts else "Indicadores: ahorro mensual y días con registro."
        rules = "Reglas: 24h antes de compras +$20 y tope de antojos." if self.weekly_expenses else "Reglas: 24h antes de compras no planificadas."

        return f"Semanal: {weekly_actions} | Mensual: {monthly_actions} | {indicators} | {rules}"

    def _handle_plan_confirmation(self, lower_msg: str) -> str:
        if lower_msg == "continuar":
            self.state = "CLOSURE"
            return self._handle_closure()
        return "Si estás listo, escribe CONTINUAR."

    def _handle_closure(self) -> str:
        strengths = "Tomaste conciencia de tus gastos y definiste metas." if self.objectives else "Identificaste hábitos clave."
        improve = "Sigue anotando cada día y revisa tus reglas anti-antojos."
        next_step = "Aplica el plan 2 semanas y evalúa tus indicadores."
        return (
            f"Logros: {strengths} | A mejorar: {improve}\n"
            f"Siguiente paso: {next_step}\n"
            "🎉 ¡Felicidades! Taller completado. Pequeños cambios constantes dan grandes resultados. Estoy aquí cuando quieras mejorar tus finanzas 💪💰"
        )

    @staticmethod
    def _safe_number(text: str):
        try:
            return float(text.replace(",", "."))
        except ValueError:
            return None


if __name__ == "__main__":
    tutor = PersonalFinanceTutor()
    print(tutor.initial_message())
    while True:
        try:
            user_input = input("Tú: ")
        except EOFError:
            break
        response = tutor.handle_message(user_input)
        print(response)
