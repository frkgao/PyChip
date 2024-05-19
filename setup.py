import setuptools

with open("README.md", encoding="utf-8") as fh:
    long_description = fh.read()


with open("./src/pychip/__init__.py", encoding="utf-8") as fh:
    for line in fh.readlines():
        if line.startswith("__version__"):
            delim = '"' if '"' in line else "'"
            version = line.split(delim)[1]
            print(f"\nPyChip Version: {version:_^20}\n")
            break
    else:
        print("Error! Cannot find 'version' when building the PyChip package")
        exit(1)


setuptools.setup(
    name="pychip",
    author="gaoxuchao",
    author_email="pychip2000@gmail.com",
    version=version,
    description="A Python-based Hardware Description Language",
    license="GNU LGPLv3.0, for details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt",
    long_description=long_description,
    long_description_content_type="text/markdown",
    keywords=["HDL", "DSL", "ASIC", "FPGA", "SoC"],
    url="https://github.com/gaoxuchao/PyChip",
    download_url="https://github.com/gaoxuchao/PyChip/releases",
    project_urls={
        "Bug Tracker": "https://github.com/gaoxuchao/PyChip/issues",
    },
    classifiers=[
        "License :: OSI Approved :: GNU LGPLv3.0",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Hardware Development :: Hardware Description Language",
        "Topic :: Hardware Development :: ASIC",
        "Topic :: Hardware Development :: FPGA",
        "Topic :: Hardware Development :: SoC",
        "Topic :: Software Development :: EDA",
        "Topic :: Software Development :: DSL",
    ],
    packages=setuptools.find_namespace_packages("src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
)
