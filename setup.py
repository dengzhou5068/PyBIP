from setuptools import setup, find_packages
from pathlib import Path

# 读取README.md文件内容
readme_path = Path('README.md')
long_description = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ''

setup(
    name='pybip',
    version='0.3.0',
    author='Zhou Deng',
    author_email='dengzho5068@foxmail.com',
    description='A tool for generating input files for Boltz-2 and Protenix, Seedfold simulations',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/dengzhou5068/PyBIP',   
    packages=find_packages(),
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: GNU General Public License v3 (GPLv3)',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
    install_requires=[
        'pyyaml>=6.0',
    ],
    entry_points={
        'console_scripts': [
            'pybip=pybip.main:main',
        ],
    },
)
