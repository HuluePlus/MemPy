from setuptools import setup, find_packages

setup(
    name="MemPy",
    version="1.0.0",
    description="Windows 进程内存操作工具，支持内存读写、DLL注入、汇编注入、Hook等功能",
    author="mjhxyz",
    author_email="mjhxyz@foxmail.com",
    url="https://github.com//MemPy",
    packages=find_packages(),
    install_requires=[
        "keystone-engine",
        "PythonOverlayLib",
        "pywin32"
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Topic :: System :: Operating System Kernels :: Windows",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires='>=3.6',
)
