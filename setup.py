import setuptools

with open("./src/pychip/__init__.py", encoding="utf-8") as fh:
    for line in fh.readlines():
        if line.startswith("__version__"):
            delim = '"' if '"' in line else "'"
            version = line.split(delim)[1]
            print(
                "\n##########################\n"
                f"# PyChip Version: {version}\n"
                "##########################\n"
            )
            break
    else:
        print("Error! Cannot find 'version' when building the PyChip package")
        exit(1)

setuptools.setup(
    author="Xuchao Gao",
    url="https://github.com/gaoxuchao/PyChip",
    packages=setuptools.find_namespace_packages("src"),
    package_dir={"": "src"},
)
