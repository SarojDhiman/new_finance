#!/usr/bin/env python3
"""
Setup configuration for Finance AI Automation Tool
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="finance-ai-tool",
    version="1.0.0",
    author="Finance AI Tool",
    description="AI-powered financial statement generation from trial balance data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Office/Business :: Financial :: Accounting",
        "Topic :: Office/Business :: Financial :: Spreadsheet",
    ],
    python_requires=">=3.8",
    install_requires=[
        "openpyxl>=3.1.0",
        "pandas>=2.0.0",
        "xlsxwriter>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "finance-ai=finance_ai_tool.main:main",
        ],
    },
)
