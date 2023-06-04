from pychip import *

class HellowWorld(Module):
    def __init__(self):
        print("hello world")


if __name__ == "__main__":
    top = Top().module_gen(HellowWorld())