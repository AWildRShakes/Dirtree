from setuptools import setup

setup(
    name='dirtree',
    version='1.0',
    py_modules=['tree_generator'],
    entry_points={
        'console_scripts': [
            'dirtree=tree_generator:main',
        ],
    },
    description='Directory tree structure generator',
    author='Your Name',
    author_email='your.email@example.com',
)