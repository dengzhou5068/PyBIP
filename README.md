```
# pybip: Boltz-2 和 Protenix 输入文件生成工具

## 项目概述
pybip是一个用于生成Boltz-2 YAML输入文件和Protenix JSON输入文件的命令行工
具。该工具能够从FASTA文件读取生物序列，从CSV文件读取化合物信息，并根据用户指定
的参数生成格式化的输入文件。

## 功能特点
- 支持Boltz-2和Protenix两种格式的输入文件生成
- 从FASTA文件读取蛋白质、DNA和RNA序列
- 从CSV文件读取化合物ID和SMILES信息
- 为Protenix生成随机种子(101-999999范围)并保存到seed.txt
- 支持多序列文件和配体配置

## 安装要求
- Python 3.6+ 
- 依赖包: argparse, csv, yaml, json, pathlib

## 使用方法
### 基本命令结构
```bash
python pybip.py <subcommand> [参数]
```
### 子命令说明 1. boltz - 生成Boltz-2 YAML文件
参数:

- --fasta : 蛋白质FASTA文件路径 (必需)
- --csv : 包含化合物ID和SMILES的CSV文件 (必需，需包含'id'和'smiles'列)
- --output-dir : YAML文件输出目录 (可选，默认当前目录)
示例:

```
python pybip.py boltz --fasta CDK9.fasta --csv test.csv 
--output-dir ./output
``` 2. protenix - 生成Protenix JSON文件
参数:

- --protein-fasta : 蛋白质FASTA文件路径 (可选，可指定多个)
- --protein-count : 蛋白质序列数量 (可选，默认1)
- --dna-fasta : DNA FASTA文件路径 (可选，可指定多个)
- --dna-count : DNA序列数量 (可选，默认1)
- --rna-fasta : RNA FASTA文件路径 (可选，可指定多个)
- --rna-count : RNA序列数量 (可选，默认1)
- --ccd-ligand : CCD配体，格式为"配体CCD名称:个数,配体CCD名称:个数" (可选)
- --csv : 包含化合物ID和SMILES的CSV文件 (必需，需包含'id'和'smiles'列)
- --output : 输出JSON文件名 (可选，默认input.json)
示例:

```
python pybip.py protenix --protein-fasta CDK9.fasta --ccd-ligand 
"CCD_P4G:1,CCD_6OI:2" --csv test.csv --output protenix_input.json
```
## 输入文件格式要求
### FASTA文件
标准FASTA格式，工具将读取第一个序列条目

```
>sequence_id
SEQUENCE_DATA
```
### CSV文件
必须包含以下列:

- id : 化合物ID
- smiles : 化合物的SMILES表示
## 输出文件说明
### Boltz-2输出
- 文件名格式: {蛋白质名称}_{化合物ID}.yaml
- 包含蛋白质序列和配体SMILES信息
### Protenix输出
- 默认文件名: input.json
- 包含所有指定的生物序列和配体信息
- 同时生成seed.txt文件，包含101-999999范围内的随机种子
## 注意事项
- 至少需要提供一种生物序列文件(蛋白质/DNA/RNA)
- CSV文件必须包含'id'和'smiles'列
- 随机种子文件(seed.txt)将保存在与输出JSON相同的目录中