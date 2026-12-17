import re

def extract_customer_data(message: str) -> dict:
    """
    Extracts customer information from a message.
    Initial implementation using keyword-based rules.
    """

    text = message.lower()

    profile = {
        "business_type": None,
        "project_type": None,
        "needs": []
    }

    # Identify business type
    business_types = {
        "clínica dental": ["clínica dental", "clinica dental", "dentista"],
        "restaurante": ["restaurante", "bar", "cafetería", "cafeteria"],
        "peluquería": ["peluquería", "peluqueria", "salón de belleza"],
        "tienda": ["tienda", "comercio", "negocio online"],
        "clínica médica": ["clínica médica", "clinica medica", "consulta médica"]
    }

    for business, keywords in business_types.items():
        if any(keyword in text for keyword in keywords):
            profile["business_type"] = business
            break

    # Identify project type
    project_types = {
        "Página web": ["página web", "pagina web", "sitio web", "web"],
        "Tienda online": ["tienda online", "ecommerce", "e-commerce"],
        "Aplicación web": ["aplicación web", "aplicacion web"],
        "Chatbot": ["chatbot", "asistente virtual"]
    }

    for project, keywords in project_types.items():
        if any(keyword in text for keyword in keywords):
            profile["project_type"] = project
            break

    # Identify customer needs
    needs_keywords = {
        "Reserva de citas": ["reservar citas", "reserva de citas", "citas online"],
        "Mostrar tratamientos": ["tratamientos", "servicios"],
        "Formulario de contacto": ["formulario de contacto", "contacto"],
        "Tienda online": ["vender productos", "venta online", "comprar online"],
        "Gestión de clientes": ["gestionar clientes", "gestión de clientes"],
        "Blog": ["blog", "artículos", "articulos"]
    }

    for need, keywords in needs_keywords.items():
        if any(keyword in text for keyword in keywords):
            profile["needs"].append(need)

    return profile


def analyze_customer_preferences(message: str) -> dict:
    """
    Detects accepted, rejected and undecided customer needs,
    as well as customer preferences.
    """

    text = message.lower().strip()

    result = {
        "needs": [],
        "rejected_needs": [],
        "undecided_needs": [],
        "preferences": {}
    }

    topics = {
        "Reserva de citas": [
            "reserva",
            "reservas",
            "reservar",
            "citas online",
            "citas por internet"
        ],
        "Formulario de contacto": [
            "formulario de contacto",
            "formulario"
        ]
    }

    uncertainty_keywords = [
        "no estoy seguro",
        "no estoy segura",
        "todavía no sé",
        "todavia no se",
        "no lo sé",
        "no lo se",
        "quizá",
        "quizas",
        "tal vez"
    ]

    negative_patterns = [
        "no quiero",
        "no necesito",
        "no me interesa",
        "prefiero no",
        "no deseo"
    ]

    positive_patterns = [
        "sí quiero",
        "si quiero",
        "quiero",
        "necesito",
        "me gustaría",
        "me gustaria",
        "prefiero",
        "deseo",
        "incluir",
        "incorporar"
    ]

    # Split the message into independent clauses.
    clauses = re.split(
        r"\bpero\b|\bsin embargo\b|\baunque\b",
        text
    )

    for clause in clauses:

        for need, keywords in topics.items():

            if not any(keyword in clause for keyword in keywords):
                continue

            is_uncertain = any(
                keyword in clause
                for keyword in uncertainty_keywords
            )

            is_negative = any(
                pattern in clause
                for pattern in negative_patterns
            )

            is_positive = any(
                pattern in clause
                for pattern in positive_patterns
            )

            if is_uncertain:
                result["undecided_needs"].append(need)

            elif is_negative:
                result["rejected_needs"].append(need)

            elif is_positive:
                result["needs"].append(need)

    # Detect preferred contact method.
    phone_keywords = [
        "llamar por teléfono",
        "llamar por telefono",
        "llamadas telefónicas",
        "llamadas telefonicas",
        "por teléfono",
        "por telefono"
    ]

    if any(keyword in text for keyword in phone_keywords):
        result["preferences"]["contact_method"] = "phone"

    # Remove duplicates while preserving order.
    for key in ["needs", "rejected_needs", "undecided_needs"]:
        result[key] = list(dict.fromkeys(result[key]))

    return result