import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name="pychip",
    version="0.0.1",
    author="gaoxuchao",
    author_email="pychip2000@gmail.com",
    description="A Python-based Hardware Description Language",
    license="Apache License 2.0, for details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt",
    long_description=long_description,
    long_description_content_type="text/markdown",
    keywords= ["HDL","hardware design","ASIC","FPGA","Verilog"],
    url="https://github.com/gaoxuchao/PyChip",
    download_url="https://github.com/gaoxuchao/PyChip/releases",
    project_urls={
        "Bug Tracker": "https://github.com/gaoxuchao/PyChip/issues",
    },
    classifiers=[
        "License :: OSI Approved :: Apache License 2.0",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12"
    ],
    packages=setuptools.find_namespace_packages("src"),
    package_dir={"":"src"},
    python_requires=">=3.8",
)