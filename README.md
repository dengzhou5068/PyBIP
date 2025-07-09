

# PyBIP

PyBIP 是一个用于为 Boltz-2 和 Protenix 生成输入文件的工具。

## 功能特点

- 读取 FASTA 文件中的蛋白质序列。
- 从 CSV 文件中读取化合物 ID 和 SMILES。
- 生成 Boltz-2 所需的 YAML 输入文件。
- 生成 Protenix 所需的 JSON 输入文件。
- 支持蛋白质、DNA 和 RNA 序列。
- 支持 CCD 配体。

## 使用方法

### 生成 Boltz-2 YAML 输入文件

```bash
python pybip.py boltz --fasta 蛋白质.fasta --csv 化合物.csv --output-dir 输出目录
```

### 生成 Protenix JSON 输入文件

```bash
python pybip.py protenix --protein-fasta 蛋白质.fasta --dna-fasta DNA.fasta --rna-fasta RNA.fasta --ccd-ligand 配体信息 --csv 化合物.csv --output 输出文件
```

## 注意事项

- CSV 文件必须包含 `id` 和 `smiles` 列。
- 如果没有指定输出目录，则默认为当前目录。
- 脚本会自动创建输出目录（如果不存在）。
- Protenix 命令会生成一个随机种子并写入 `seed.txt` 文件。