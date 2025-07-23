from setuptools import setup, find_packages

setup(
    name='pybip',
    version='0.1.0',
    author='Zhou Deng',
    author_email='dengzho5068@foxmail.com',
    description='A tool for generating input files for Boltz and Protenix simulations',
    long_description=open('README.md').read() if open('README.md').exists() else '',
    long_description_content_type='text/markdown',
    url='https://gitee.com/coding_playground/pybip',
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
            'pybip=pybip:main',
        ],
    },
)