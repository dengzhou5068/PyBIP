# pybip.py - 输入文件生成工具

## 项目简介
pybip.py是一个用于生成Boltz-2 YAML输入文件和Protenix JSON输入文件的Python工具。该工具能够从FASTA文件读取生物序列，从CSV文件获取化合物信息，并根据用户指定的参数生成相应的输入文件。

## 功能特点
- 支持Boltz-2和Protenix两种格式的输入文件生成
- 从FASTA文件读取蛋白质、DNA和RNA序列
- 从CSV文件获取化合物ID和SMILES信息
- 支持CCD配体的指定和计数
- 自动生成随机种子文件(seed.txt)，种子范围101-999999
- 灵活的命令行参数配置

## 安装要求
- Python 3.6+ 
- 依赖库: PyYAML

安装依赖:
```bash
pip install pyyaml
```

## 使用方法
### 基本命令格式
```bash
python pybip.py <子命令> [参数]
```

### 子命令说明
#### 1. boltz - 生成Boltz-2 YAML文件
用于生成Boltz-2所需的YAML格式输入文件。

**参数:**
- `--fasta`: 必需，蛋白质FASTA文件路径
- `--csv`: 必需，包含化合物ID和SMILES的CSV文件（必须包含'id'和'smiles'列）
- `--output-dir`: 可选，YAML文件输出目录（默认：当前目录）

**示例:**
```bash
python pybip.py boltz --fasta CDK9.fasta --csv test.csv --output-dir ./output
```

**输出:**
生成以"蛋白质名称_化合物ID.yaml"命名的文件，如`CDK9_1.yaml`

#### 2. protenix - 生成Protenix JSON文件
用于生成Protenix所需的JSON格式输入文件。

**参数:**
- `--protein-fasta`: 可选，蛋白质FASTA文件路径（一个或多个）
- `--protein-count`: 可选，蛋白质序列数量（默认：1）
- `--dna-fasta`: 可选，DNA FASTA文件路径（一个或多个）
- `--dna-count`: 可选，DNA序列数量（默认：1）
- `--rna-fasta`: 可选，RNA FASTA文件路径（一个或多个）
- `--rna-count`: 可选，RNA序列数量（默认：1）
- `--ccd-ligand`: 可选，CCD配体，格式为"配体CCD名称:个数,配体CCD名称:个数"
- `--csv`: 必需，CSV文件必须包含"id"和"smiles"列
- `--output`: 可选，输出JSON文件名（默认：input.json）

**示例:**
```bash
python pybip.py protenix --protein-fasta CDK9.fasta --protein-count 2 --ccd-ligand "CCD_P4G:1,CCD_6OI:2" --csv test.csv --output protenix_input.json
```

**输出:**
- 指定的JSON文件（如protenix_input.json）
- 随机种子文件seed.txt（位于JSON文件同一目录）

## 文件说明
- **FASTA文件**: 标准FASTA格式，工具将读取第一个序列
- **CSV文件**: 必须包含'id'列（化合物ID）和'smiles'列（化合物SMILES表达式）
- **YAML输出**: Boltz-2输入文件，包含蛋白质序列和配体信息
- **JSON输出**: Protenix输入文件，包含序列信息和配体配置
- **seed.txt**: 随机种子文件，包含101-999999之间的整数

## 注意事项
1. 确保CSV文件包含正确的列名（'id'和'smiles'）
2. FASTA文件应只包含一个序列，或确保目标序列位于文件第一个
3. 当同时提供多种类型序列（蛋白质、DNA、RNA）时，所有序列将被包含在输出中
4. CCD配体格式必须正确，如"CCD_NAME:count"，多个配体用逗号分隔
5. 种子文件将自动生成在与输出JSON文件相同的目录下

## 错误处理
- 如果FASTA文件中未找到序列，程序将抛出ValueError
- 如果CSV文件缺少必要的列，程序将抛出ValueError
- 如果未提供任何序列文件（蛋白质/DNA/RNA），程序将抛出ValueError