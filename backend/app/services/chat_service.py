
from app.services.llm_service import generate_llm_response

def detect_intent(message: str) -> str:
    """
    Detects the commercial intent of a customer message.
    Initial implementation using keyword-based rules.
    """

    text = message.lower().strip()

    intents = {
        "price": [
            "cuánto cuesta",
            "cuanto cuesta",
            "precio",
            "presupuesto",
            "coste",
            "costo"
        ],
        "features": [
            "funcionalidades",
            "qué puede incluir",
            "que puede incluir",
            "qué opciones",
            "que opciones",
            "qué se puede hacer",
            "reservas online",
            "zona privada",
            "vender productos"
        ],
        "timeline": [
            "cuánto tarda",
            "cuanto tarda",
            "plazo",
            "tiempo de desarrollo",
            "cuándo estaría",
            "cuando estaria"
        ],
        "services": [
            "qué servicios",
            "que servicios",
            "qué ofrecéis",
            "que ofreceis",
            "qué ofrecéis",
            "que ofreceis"
        ]
    }

    for intent, keywords in intents.items():
        if any(keyword in text for keyword in keywords):
            return intent

    return "general"


def has_assistant_asked(history: list, topic: str) -> bool:
    """
    Checks whether the assistant has already asked
    the customer about a specific topic.
    """

    topic_keywords = {
        "reservations": [
            "reserva",
            "reservas",
            "citas online"
        ],
        "contact": [
            "formulario de contacto",
            "datos de contacto",
            "contacto"
        ],
        "budget": [
            "presupuesto",
            "precio",
            "coste"
        ],
        "business": [
            "tipo de negocio",
            "qué negocio",
            "que negocio"
        ]
    }

    keywords = topic_keywords.get(topic, [])

    for entry in history:
        if entry.get("role") != "assistant":
            continue

        content = entry.get("content", "").lower()

        # Only consider messages containing a question.
        if "?" not in content:
            continue

        if any(keyword in content for keyword in keywords):
            return True

    return False


def get_next_question(history: list, customer_profile: dict) -> str:
    """
    Returns the next commercial discovery question
    based on conversation history and customer data.
    """

    business_type = customer_profile.get("business_type")
    project_type = customer_profile.get("project_type")
    needs = customer_profile.get("needs", [])

    if not business_type and not has_assistant_asked(history, "business"):
        return "¿Qué tipo de negocio tienes?"

    if not project_type:
        return "¿Qué tipo de proyecto necesitas desarrollar?"

    if (
        "Reserva de citas" not in needs
        and not has_assistant_asked(history, "reservations")
    ):
        return "¿Necesitas incorporar reservas de citas online?"

    if (
        "Formulario de contacto" not in needs
        and not has_assistant_asked(history, "contact")
    ):
        return "¿Te gustaría incluir un formulario de contacto?"

    if not has_assistant_asked(history, "budget"):
        return "¿Tienes un presupuesto aproximado para este proyecto?"

    return "¿Hay algún otro requisito que debamos tener en cuenta?"





def generate_rule_based_response(
    message: str,
    history: list,
    customer_profile: dict
) -> str:
    """
    Generates contextual commercial responses
    using intent detection and customer information.
    """

    intent = detect_intent(message)

    business_type = customer_profile.get("business_type")
    project_type = customer_profile.get("project_type")
    needs = customer_profile.get("needs", [])

    business_text = (
        f" para tu {business_type}"
        if business_type
        else ""
    )

    project_text = (
        f" tu proyecto de {project_type.lower()}"
        if project_type
        else " tu proyecto"
    )

    needs_text = (
        ", ".join(needs)
        if needs
        else "las funcionalidades que necesites"
    )

    if intent == "price":
        return (
            f"¡Claro! El presupuesto para{project_text}"
            f"{business_text} dependerá de las funcionalidades. "
            f"Hasta ahora hemos identificado: {needs_text}. "
            "¿Tienes alguna otra necesidad que debamos incluir?"
        )

    if intent == "features":
                return (
            f"¡Buena pregunta! Para{project_text}"
            f"{business_text} podemos incorporar funcionalidades "
            "como formularios de contacto, reservas online, "
            "áreas privadas o integración con otros sistemas. "
            f"Actualmente tenemos identificadas estas necesidades: "
            f"{needs_text}. "
            f"{get_next_question(history, customer_profile)}"
        )

    if intent == "timeline":
        return (
            f"El plazo de desarrollo de{project_text}"
            f"{business_text} dependerá de su complejidad "
            "y de las funcionalidades acordadas. "
            "Primero podemos definir los requisitos "
            "para realizar una estimación."
        )

    if intent == "services":
        return (
            "Ofrecemos desarrollo de páginas web, "
            "tiendas online, aplicaciones web y chatbots. "
            "También podemos integrar funcionalidades "
            "adaptadas a las necesidades de cada negocio."
        )

    if project_type and business_type:
        return (
            f"¡Perfecto! Seguimos trabajando en{project_text}"
            f"{business_text}. ¿Qué otro detalle te gustaría definir?"
            f"{get_next_question(history, customer_profile)}"
        )

    return (
        "Gracias por contactar con nosotros. "
        f"He recibido tu consulta: {message}. "
        "Cuéntame un poco más sobre tu negocio "
        "y qué necesitas."
    )

def generate_response(
    message: str,
    history: list,
    customer_profile: dict
) -> str:

    try:
        return generate_llm_response(
            message=message,
            history=history,
            customer_profile=customer_profile
        )

    except (RuntimeError, ValueError) as error:
        print(f"LLM unavailable. Using fallback: {error}")

        return generate_rule_based_response(
            message,
            history,
            customer_profile
        )
