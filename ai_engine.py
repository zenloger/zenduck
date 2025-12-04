from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langchain_deepseek import ChatDeepSeek
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
import operator
import config

# Определяем схему выходного JSON
class OutputSchema(BaseModel):
    response: str = Field(description="Ответ модели")
    next_stage: bool = Field(description="true, если студент успешно прошёл и получил ключ и делаем переход к следующей стадии")
    message_reaction: str = Field(description="Одно из возможных стандартных реакций либо пробел если не нужна реакция (не злоупотребляй реакциями): 👍 👎 ❤️ 🔥 🥰 👏 😁 🤔 🤯 😱 🤬 😢 🎉 🤩 🤮 💩 🙏 👌 🕊 🤡 🥱 🥴 😍 🐳 ❤️‍🔥 🌚 🌭 💯 🤣 ⚡ 🍌 🏆 💔 🤨 😐 🍓 🍾 💋 🖕 😈 😴 😭 🤓 👻 👨‍💻 👀 🎃 🙈 😇 😨 🤝 ✍️ 🤗 🎅 🎄 ☃️ 💅 🤪 🗿 🆒 💘 🙉 🦄 😘 💊 🙊 😎 👾 🤷‍♂️ 🤷 🤷‍♀️ 😡")

# Определяем состояние графа
class GraphState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    output: dict

# Инициализируем DeepSeek модель
model = ChatDeepSeek(
    model="deepseek-chat",
    api_key=config.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

# Создаем парсер JSON
parser = JsonOutputParser(pydantic_object=OutputSchema)

# Функция обработки сообщений
def process_messages(state: GraphState) -> GraphState:
    messages = state["messages"]
    
    # Добавляем инструкцию для форматирования вывода
    system_message = SystemMessage(
        content=f"Ответь на последнее сообщение. {parser.get_format_instructions()}"
    )
    
    # Вызываем модель
    response = model.invoke([system_message] + list(messages))
    
    # Парсим JSON ответ
    try:
        parsed_output = parser.parse(response.content)
    except:
        parsed_output = {"response": response.content}

    return {
        "messages": [response],
        "output": parsed_output
    }

def repair_output(state: GraphState) -> GraphState:
    print("Я чиню output....")
    
    output = state.get("output", {})
    message = "Поправь пожалуйста json код, он некорректный.\n"
    if output.get("response", None) is None:
        message += "Отсутствует поле response. "
    if output.get("next_stage", None) is None:
        message += "Отсутствует поле next_stage. "
    if output.get("message_reaction", None) is None:
        message += "Отсутствует поле message_reaction. "

    system_message = SystemMessage(
        content=f"{message}. Вот тебе ещё раз инструкция по тому, как надо: {parser.get_format_instructions()}"
    )

    response = model.invoke([system_message] + list(state["messages"]))

    try:
        parsed_output = parser.parse(response.content)
    except:
        parsed_output = {"response": response.content}

    return {
        "messages": [response],
        "output": parsed_output
    }
    
    
# Функция обработки сообщений
def check_output(state: GraphState) -> str:
    output = state.get("output", {})
    valid = True
    message = ""
    if output.get("response", None) is None:
        valid = False
    if output.get("next_stage", None) is None:
        valid = False
    if output.get("message_reaction", None) is None:
        valid = False
    
    if not valid:
        return "repair"
    return END


# Создаем граф
workflow = StateGraph(GraphState)

# Добавляем узел обработки
workflow.add_node("process", process_messages)
workflow.add_node("repair", repair_output)

# Устанавливаем точку входа
workflow.set_entry_point("process")

# Добавляем переходы
workflow.add_conditional_edges("process", check_output)
workflow.add_conditional_edges("repair", check_output)

# Компилируем граф
app = workflow.compile()

def invoke(input_messages: list[dict]) -> dict:
    # Преобразуем в формат LangChain
    messages = []
    for msg in input_messages:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "system":
            messages.append(SystemMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))
    return app.invoke({"messages": messages, "output": {}})["output"]

# Пример использования
if __name__ == "__main__":
    # Входные данные в формате messages
    input_messages = [
        {"role": "user", "content": "Привет, как дела?"},
        {"role": "assistant", "content": "Отлично! Чем могу помочь?"},
        {"role": "user", "content": "Объясни что такое LangGraph"}
    ]

    # Запускаем граф
    result = invoke(input_messages)
    
    # Получаем JSON объект на выходе
    print(result["output"])
