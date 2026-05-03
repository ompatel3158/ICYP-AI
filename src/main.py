from agent import run_agent_loop, Memory
from audio import listen_stt, speak_tts
import time

print("Initializing Fully Contained Local PC Agent on B:\AgentWorkspace...")

def main():
    memory = Memory()
    
    speak_tts("Hello. I am initialized and restricted to workspace. I am listening.")
    
    while True:
        print("\n--- Waiting for command ---")
        prompt = listen_stt()
        
        if prompt.lower().startswith("stop agent") or prompt.lower().startswith("exit agent"):
            speak_tts("Shutting down the local agent.")
            print("Exiting...")
            break
            
        if prompt.strip():
            print(f"Action Triggered by: '{prompt}'")
            
            # Execute main loop
            try:
                run_agent_loop(prompt, memory)
            except Exception as e:
                print(f"Agent Error: {str(e)}")
                speak_tts("I encountered an error trying to process your command.")
        else:
            time.sleep(1) # Chill cycle

if __name__ == "__main__":
    main()
