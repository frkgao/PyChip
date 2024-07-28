from pychip import *


class HelloWorld(Module):
    def __init__(self):
        print("hello world")


if __name__ == "__main__":
    top = Top(HelloWorld()).rtl_gen()
