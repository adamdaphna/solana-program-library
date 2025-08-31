#!/usr/bin/env python3
"""
Grok Tool Assistant - Conversation loop with tool calls
"""

import json
import requests
import os
import subprocess

class GrokToolAssistant:
    def __init__(self, api_key):
        self.api_key = api_key
        self.messages = []
        self.tools = self._define_tools()
    
    def _define_tools(self):
        """Define available tools"""
        return {
            "search_web": self._search_web,
            "read_file": self._read_file,
            "write_file": self._write_file,
            "run_command": self._run_command,
            "list_directory": self._list_directory
        }
    
    def _search_web(self, query):
        return f"Search results for: {query}"
    
    def _read_file(self, file_path):
        try:
            with open(file_path, 'r') as f:
                return f.read()
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _write_file(self, file_path, content):
        try:
            with open(file_path, 'w') as f:
                f.write(content)
            return "File written successfully"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _run_command(self, command):
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            return f"Output: {result.stdout}\nError: {result.stderr}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _list_directory(self, path="."):
        try:
            files = os.listdir(path)
            return "\n".join(files)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def send_request_to_grok(self, messages):
        """Send request to Grok API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "grok-beta",
            "messages": messages,
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "search_web",
                        "description": "Search the web",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string"}
                            },
                            "required": ["query"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "read_file",
                        "description": "Read file",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "file_path": {"type": "string"}
                            },
                            "required": ["file_path"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "write_file",
                        "description": "Write file",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "file_path": {"type": "string"},
                                "content": {"type": "string"}
                            },
                            "required": ["file_path", "content"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "run_command",
                        "description": "Run command",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "command": {"type": "string"}
                            },
                            "required": ["command"]
                        }
                    }
                },
                {
                    "type": "function",
                    "function": {
                        "name": "list_directory",
                        "description": "List directory",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "path": {"type": "string"}
                            }
                        }
                    }
                }
            ]
        }
        
        try:
            response = requests.post(
                "https://api.x.ai/v1/chat/completions",
                headers=headers,
                json=payload
            )
            return response.json()
        except Exception as e:
            return {"choices": [{"message": {"content": f"Error: {str(e)}", "role": "assistant"}}]}
    
    def execute_tool_calls(self, tool_calls):
        """Execute tool calls"""
        results = []
        
        for tool_call in tool_calls:
            if tool_call["type"] == "function":
                name = tool_call["function"]["name"]
                args = json.loads(tool_call["function"]["arguments"])
                
                if name in self.tools:
                    result = self.tools[name](**args)
                    results.append({
                        "type": "tool_result",
                        "tool_call_id": tool_call["id"],
                        "content": str(result)
                    })
        
        return results
    
    def run_conversation_loop(self):
        """Main conversation loop"""
        print("Grok Tool Assistant - Type 'quit' to exit")
        
        while True:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            # Add user message
            self.messages.append({"role": "user", "content": user_input})
            
            # Send to Grok
            response = self.send_request_to_grok(self.messages)
            assistant_message = response["choices"][0]["message"]
            self.messages.append(assistant_message)
            
            # Print response
            print(f"\nGrok: {assistant_message.get('content', '')}")
            
            # Handle tool calls
            if "tool_calls" in assistant_message:
                print("\nExecuting tools...")
                
                tool_results = self.execute_tool_calls(assistant_message["tool_calls"])
                
                # Add tool results
                for result in tool_results:
                    self.messages.append({
                        "role": "tool",
                        "content": result["content"],
                        "tool_call_id": result["tool_call_id"]
                    })
                
                # Get final response
                final_response = self.send_request_to_grok(self.messages)
                final_message = final_response["choices"][0]["message"]
                self.messages.append(final_message)
                
                print(f"\nGrok: {final_message.get('content', '')}")

def main():
    api_key = os.getenv("GROK_API_KEY")
    
    if not api_key:
        print("Error: Set GROK_API_KEY environment variable")
        return
    
    assistant = GrokToolAssistant(api_key)
    assistant.run_conversation_loop()

if __name__ == "__main__":
    main()
