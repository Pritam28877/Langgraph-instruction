"""Setup script for the LangGraph project"""

from setuptools import setup, find_packages

setup(
    name="langgraph-project",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        line.strip()
        for line in open("requirements.txt").readlines()
        if line.strip() and not line.startswith("#")
    ],
    python_requires=">=3.9",
    author="Your Name",
    description="A comprehensive LangGraph development environment for building stateful LLM applications",
)

