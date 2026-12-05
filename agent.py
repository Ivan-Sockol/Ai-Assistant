from openai import AsyncClient
from openai.types.chat import ChatCompletionToolUnionParam, ChatCompletionMessageParam
import json

from tools import (calculate, remember_fact, recall_facts, search_internet, 
                   create_task, get_all_tasks, mark_task_done)
from rag import search_knowledge_base

client = AsyncClient(
    api_key="",
    base_url=""
)

tools :list[ChatCompletionToolUnionParam] = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Вычисляет математические операции",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Например: '2 + 2 * 2'"
                    }
                },
                "reqired": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remember_fact",
            "description": "Запоминает важные факты и сохраняет в файл",
            "parameters": {
                "type": "object",
                "properties": {
                    "fact": {
                        "type": "string",
                        "description": "Например: Имя, возраст..."
                    }
                },
                "reqired": ["fact"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recall_facts",
            "description": "Читает сохраненные факты",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_internet",
            "description": "Ищет актуальную информацию в интернете. Используй для новостей, погоды, курсов валют и фактов из реального мира.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос (например, 'погода в Москве')"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Ищет информацию в документации Python. Используй, если пользователь спрашивает про синтаксис Python, функции, списки и т.д.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос (например, 'как создать список')"
                    }
                },
                "reqired": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_task", 
            "description": "Создает новую задачу в трекере. Используй, когда пользователь просит что-то запомнить или сделать.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_all_tasks", 
            "description": "Показывает список всех текущих задач.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": ""
                    }
                },
                "required": ["task_id"]

            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_task_done",
            "description": "Отмечает задачу как выполненную по её ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": "integer",
                    "description": "ID задачи, которую нужно завершить"
                },
                "required": ["task_id"]
            }
        }
        
    }
    
]

async def run_agent(user_message: str, max_iteration=5):
    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": "Ты — AI-ассистент. Ты умеешь считать, искать в интернете, искать в документах, запоминать факты и управлять списком задач (создавать, показывать, выполнять)."},
        {"role": "user", "content": user_message}
    ]

    for iteration in range(max_iteration):
        print(f"\n--- Итерация {iteration + 1} ---")

        response = await client.chat.completions.create(
            model="gemini-3.1-flash-lite",
            messages=messages,
            tools=tools,
            temperature=0
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return message.content

        messages.append(message)

        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            if func_name == "calculate":
                # 1. Безопасно пытаемся достать аргумент
                expression = arguments.get("expression")
                # 2. Если аргумента нет — возвращаем модели ошибку (а не роняем сервер)
                if expression is None:
                    result = "Ошибка: ты не передал аргумент 'expression'. Вызови функцию заново с математическим выражением."
                else:
                    result = calculate(expression)    
            elif func_name == "remember_fact":
                result = remember_fact(arguments["fact"])
            elif func_name == "recall_facts":
                result = recall_facts()
            elif func_name == "search_internet":
                result = search_internet(arguments["query"])
            elif func_name == "search_knowledge_base":
                result = search_knowledge_base(arguments["query"])
            elif func_name == "create_task":
                result = create_task(arguments["title"])
            elif func_name == "get_all_tasks":
                result = get_all_tasks()
            elif func_name == "mark_task_done":
                task_id = int(arguments["task_id"])
                result = mark_task_done(task_id)
            else:
                result = "Неизвестный инструмент"

            print(f"Вызван {func_name}, результат {result[:100]}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    return "Агент не смог решить задачу за отведенное время."