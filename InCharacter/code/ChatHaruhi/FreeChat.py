import os
from .utils import response_postprocess, tiktokenizer

class FreeChat:
    def __init__(self, role_name, system_prompt, memory = None, llm = 'openai'):
        self.role_name = role_name
        self.system_prompt = system_prompt
        self.memory = memory
        self.llm = llm
        self.dialogue_bra_token = '「'
        self.dialogue_ket_token = '」'
        self.narrator = ['旁白', '', 'scene','Scene','narrator' , 'Narrator']
        if llm == 'openai' or llm.startswith('gpt'):
            self.llm, self.tokenizer = self.get_models('openai')
        elif llm.startswith('gemini'):
            model_name = llm
            self.llm, self.tokenizer = self.get_models(model_name)
        else:
            print(f'warning! undefined llm {llm}, use openai instead.')
            self.llm, self.tokenizer = self.get_models('openai')

    def get_models(self, model_name):
        
        print(f'Initializing model {model_name}')

        # return the combination of llm, embedding and tokenizer
        if model_name == 'openai':
            from .LangChainGPT import LangChainGPT
            return (LangChainGPT(), tiktokenizer)
        elif model_name == 'debug':
            from .PrintLLM import PrintLLM
            return (PrintLLM(), tiktokenizer)
        elif model_name == 'spark':
            from .SparkGPT import SparkGPT
            return (SparkGPT(), tiktokenizer)
        elif model_name == 'GLMPro':
            from .GLMPro import GLMPro
            return (GLMPro(), tiktokenizer)
        elif model_name == 'ernie3.5':
            from .ErnieGPT import ErnieGPT
            return (ErnieGPT(), tiktokenizer)
        elif model_name == 'ernie4.0':
            from .ErnieGPT import ErnieGPT
            return (ErnieGPT(model="ernie-bot-4"), tiktokenizer)
        elif model_name == "ChatGLM2GPT":
            from .ChatGLM2GPT import ChatGLM2GPT, GLM_tokenizer
            return (ChatGLM2GPT(), GLM_tokenizer)
        elif model_name == "BaiChuan2GPT":
            from .BaiChuan2GPT import BaiChuan2GPT, BaiChuan_tokenizer
            return (BaiChuan2GPT(), BaiChuan_tokenizer)
        elif model_name == "BaiChuanAPIGPT":
            from .BaiChuanAPIGPT import BaiChuanAPIGPT
            return (BaiChuanAPIGPT(), tiktokenizer)
        elif model_name == "foo":
            from .FooLLM import FooLLM
            return (FooLLM(), tiktokenizer)
        elif model_name.startswith('gemini'):
            from .LangChainGPT import LangChainGPT
            model = LangChainGPT()

            from langchain_google_genai import ChatGoogleGenerativeAI
            GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
            model.chat = ChatGoogleGenerativeAI(model=model_name, google_api_key=GOOGLE_API_KEY, convert_system_message_to_human=True)
            return (model, tiktokenizer)
        
        elif "llama" in model_name:
            # from .llama2 import ChatLLaMA
            # return (ChatLLaMA(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()

            if model_name == 'llama2-7b':
                model.chat = ChatOpenAI(model='<your model path>', api_key='EMPTY', base_url='<your url>') 
            elif model_name == 'llama2-13b':
                model.chat = ChatOpenAI(model='<your model path>', api_key='EMPTY', base_url='<your url>') 

            from transformers import AutoTokenizer
            tokenizer_llama = AutoTokenizer.from_pretrained(
                "meta-llama/Llama-2-7b-chat-hf", 
                use_fast=True,
                trust_remote_code=True
            )

            def llama_tokenizer(text):
                return len(tokenizer_llama.encode(text))

            return (model, llama_tokenizer)
        elif "characterglm6b" == model_name:
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()

            model.chat = ChatOpenAI(model='thu-coai/CharacterGLM-6B', api_key='EMPTY', base_url='http://127.0.0.1:2184/v1') 

            return (model, tiktokenizer)

        elif "qwen" in model_name:
            # from.qwen import ChatQwen
            # return (ChatQwen(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()
            model.chat = ChatOpenAI(model='Qwen/Qwen-7B-Chat', api_key='EMPTY', base_url='http://127.0.0.1:2184/v1') 

            return (model, tiktokenizer)
        
        elif model_name ==  "phi":
            from.phi import Chatphi
            return (Chatphi(), tiktokenizer)
        elif "Mixtral" in model_name:
            # from.Mixtral import ChatMixtral
            # return (ChatMixtral(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()
            model.chat = ChatOpenAI(model='<your model path>', api_key='EMPTY', base_url='<your url>') 

            return (model, tiktokenizer)
        elif model_name ==  "Qwen-118k":
            from .Qwen118k2GPT import Qwen118k2GPT
            return (Qwen118k2GPT(), tiktokenizer)
        elif "mistral" == model_name:
            # from.mistral import ChatMistral
            # return (ChatMistral(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()
            model.chat = ChatOpenAI(model='mistralai/Mistral-7B-Instruct-v0.2', api_key='EMPTY', base_url='<your url>') 

            return (model, tiktokenizer)
        elif "mistral-rp" == model_name:
            # from.mistral import ChatMistral
            # return (ChatMistral(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()
            model.chat = ChatOpenAI(model='<your model path>', api_key='EMPTY', base_url='<your url>') 

            return (model, tiktokenizer)

        elif "openChat" in model_name:
            # from.openChat import ChatOpenChat
            # return (ChatOpenChat(), tiktokenizer)
            from .LangChainGPT import LangChainGPT
            from langchain.chat_models import ChatOpenAI
            model = LangChainGPT()
            model.chat = ChatOpenAI(model='<your model path>', api_key='EMPTY', base_url='<your url>') 
  

            return (model, tiktokenizer)
        
        else:
            print(f'warning! undefined model {model_name}, use openai instead.')
            from .LangChainGPT import LangChainGPT
            return (LangChainGPT(), tiktokenizer)
    def chat(self, text, role, nth_test):
        
        self.llm.initialize_message()
        
        self.llm.system_message(self.system_prompt)
        print(self.system_prompt)
        if self.memory is not None:
            self.llm.user_message(self.memory)
            # print(self.memory)
        query = self.get_query_string(text, role)
        print(query)

        self.llm.user_message(query)
        
        
        response_raw = self.llm.get_response()

        response = response_postprocess(response_raw, self.dialogue_bra_token, self.dialogue_ket_token)
        print(response)
        return response
    def get_query_string(self, text, role):
        if role in self.narrator:
            return role + ":" + text
        else:
            return f"{role}:{self.dialogue_bra_token}{text}{self.dialogue_ket_token}"