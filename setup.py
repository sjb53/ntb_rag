from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="nepal-tourism-rag-guide",
    version="1.0.0",
    author="Nepal Tourism RAG Team",
    author_email="contact@nepaltourismguide.dev",
    description="Intelligent virtual travel guide for Nepal tourism using RAG",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/nepal-tourism-rag-guide",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Travelers",
        "Topic :: Travel :: Tourism",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        line.strip() for line in open("requirements.txt").readlines()
    ],
    entry_points={
        "console_scripts": [
            "nepal-tourism-guide=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "nepal_tourism_rag": ["data/*.json", "assets/*"],
    },
)