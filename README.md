# Grok Tool Assistant

A Python implementation of a conversation loop with Grok that handles tool calls and maintains conversation context.

## Features

- **Conversation Loop**: Maintains chat history and context
- **Tool Execution**: Automatically executes tools when Grok requests them
- **Built-in Tools**: 
  - `search_web`: Simulated web search
  - `read_file`: Read file contents
  - `write_file`: Write content to files
  - `run_command`: Execute shell commands
  - `list_directory`: List directory contents

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your Grok API key:
   ```bash
   export GROK_API_KEY="your-api-key-here"
   ```

3. Run the assistant:
   ```bash
   python grok_assistant.py
   ```

## Usage

The assistant follows this conversation flow:

1. **User Input**: Type your message
2. **Grok Response**: Grok processes your request and may request tool calls
3. **Tool Execution**: If tools are requested, they are automatically executed
4. **Final Response**: Grok provides a final response incorporating tool results

Type `quit` or `exit` to end the conversation.

## Architecture

The implementation follows the pseudocode structure:

```python
# Step 1: Send user request
messages += {user_message}
response = send_request_to_grok(messages)

# Step 2: Handle tool calls if present
if response contains tool_calls:
    tool_results = execute_tools(tool_calls)
    messages += tool_results
    
# Step 3: Get final response
final_response = send_request_to_grok(messages)
```

## Customization

You can easily add new tools by:
1. Adding the tool function to the `_define_tools()` method
2. Adding the tool definition to the `send_request_to_grok()` payload
3. Implementing the tool logic in a new method

## Requirements

- Python 3.7+
- Grok API access
- Internet connection for API calls
