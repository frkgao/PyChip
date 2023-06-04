import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name="pychip",
    version="0.0.1",
    author="gaoxuchao",
    author_email="pychip2000@gmail.com",
    description="A python-based Hardware Description Language",
    long_description=long_description,
    long_description_content_type="text/markdown",
    keywords= ["HDL","hardware design","ASIC","FPGA","Verilog"],
    url="https://github.com/gaoxuchao/PyChip",
    project_urls={
        "Bug Tracker": "https://github.com/gaoxuchao/PyChip/issues",
    },
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: Apache License 2.0",
        "Operating System :: OS Independent",
    ],
    packages=setuptools.find_packages(exclude=["tests"]),
    python_requires=">=3.8",
)