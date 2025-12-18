"""
Setup script for Dynamic Conversation SDK
"""
from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="dynamic-conversation-sdk",
    version="1.0.0",
    description="Dynamic Conversation SDK: Using Context-Aware Empathy to Shift Conversational Tone",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Dynamic Conversation Team",
    author_email="support@dynamicconv.com",
    url="https://github.com/dynamicconv/sdk",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "langchain>=0.1.0",
        "langgraph>=0.0.20",
        "openai>=1.0.0",
        "requests>=2.31.0",
        "python-dateutil>=2.8.2",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "voice": [
            "pyttsx3>=2.90",
            "speechrecognition>=3.10.0",
        ],
        "health": [
            "google-api-python-client>=2.100.0",
        ],
        "calendar": [
            "google-api-python-client>=2.100.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    keywords="conversation ai sdk langchain langgraph empathy mood tone",
    project_urls={
        "Documentation": "https://docs.dynamicconv.com",
        "Source": "https://github.com/dynamicconv/sdk",
        "Tracker": "https://github.com/dynamicconv/sdk/issues",
    },
)

