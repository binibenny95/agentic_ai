import anthropic
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()  # reads ANTHROPIC_API_KEY (and CLAUDE_MODEL)
client = anthropic.Anthropic()
messages =[]


def call_llm(user_prompt,max_steps = 10):
    tools =[
        {
            'name': 'get_time',
            'description': 'Get the current time',
            'input_schema':{
                'type' : 'object',
                'properties': {},
                'required':[]
            }
        },
        {
            'name': 'calculator',
            'description': 'Evaluate the matematical expression',
            'input_schema':{
                'type':'object',
                'properties':{
                    'expression':{'type':'string'}
                    },
                'required':['expression']    
            }
        },
        {
             'name': 'save_note',
             'description': 'Save a note to a file',
             'input_schema':{
                 'type':'object',
                 'properties':{
                     'note':{'type':'string'}
                     },
                 'required':['note']    
             }
        }
    ]
    messages.append({"role": "user", "content": user_prompt})
    for step in range(max_steps):
        response = client.messages.create(
            model='claude-haiku-5-5',
            max_tokens=500,
            system="You are a helpful assistant that can use tools to answer questions.",
            tools=tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != 'tool_use':
            return response.content[0].text   # model is done -> exit loop

        results = []
        for block in response.content:
            if block.type == 'tool_use':
                try:
                    output = functions[block.name](**block.input)
                except Exception as e:
                    output = f"Error: {e}"
                results.append({"type": "tool_result",
                                "tool_use_id": block.id,
                                "content": str(output)})
        messages.append({"role": "user", "content": results})

    return "Stopped: too many steps."


def get_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculator(expression):
    return str(eval(expression, {"__builtins__": {}}))

def save_note(note):
    with open('notes.txt', 'a') as f:
        f.write(note + '\n')
    return "Note saved."

functions = {
    'get_time': get_time,
    'calculator': calculator,
    'save_note': save_note  
}


print(call_llm(
    "What's today's date? Calculate how many hours are in 37 weeks, "
    "then save a note with both answers."
))
