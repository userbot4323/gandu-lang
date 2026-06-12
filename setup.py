from setuptools import setup, find_packages

setup(
    name='gandu-lang',
    version='1.0.0',
    description='🐒 The Most Powerful Desi Programming Language — Code likh, duniya hila!',
    long_description=open('README.md', encoding='utf-8').read(),
    long_description_content_type='text/markdown',
    author='Tijil Kumar',
    author_email='kumartijil11@gmail.com',
    url='https://github.com/tijilkumar/gandu-lang',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'gandu=gandu.cli:main',
        ],
    },
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.8',
    extras_require={
        'telegram': ['python-telegram-bot>=20.0'],
        'http': ['requests>=2.28.0'],
        'all': ['python-telegram-bot>=20.0', 'requests>=2.28.0'],
    },
)
