# b1043_pre

## Repo简介

这是一个基于匹配投注策略的赛马分析脚本，用于评估"额外位置"投注机会的盈利能力。项目主要功能包括：

**项目名称**：Extra Place Catcher - 赛马额外位置投注分析工具

**主要功能**：
- 计算匹配投注所需的 lay stake 大小
- 评估每个投注所需的 lay liability（交易所账户资金要求）
- 计算 Qualifying Loss (QL)：每次投注的资格成本
- 计算马匹获得第5名时的利润（Profit on 5th）
- 生成 Bet Rating（0-100）：基于 QL 评估投注的有利程度
- 计算 Extra Place Probability：马匹获得第5名的估计概率
- 按 Bet Rating 对马匹进行排名
- 根据银行资金上限（£1000）过滤投注

**技术栈**：
- Python 3
- 内置库：csv, math

**项目结构**：
- `extra_place_catcher.py` - 主程序文件，包含所有核心逻辑
- `racecard.csv` - 赛马卡片数据（比赛和赛马信息）
- `lay_win_odds.csv` - 交易所 lay win 赔率数据
- `lay_place_odds.csv` - 交易所 lay place 赔率数据
- `Dockerfile` 和构建脚本 - Docker 容器化支持
- `README.md` - 项目说明文档

**核心算法**：
- 匹配投注策略：在标准博彩公司下注，同时在 lay 交易所进行对冲
- 利用博彩公司提供的额外位置（如 top 5）与交易所（top 4）的差异创造盈利机会
- 通过计算 QL 和 EP Probability 来评估投注价值

**输出格式**：
生成一个详细的表格，显示每匹马的排名、赔率、stake、liability、QL、Bet Rating、第5名利润、EP Probability 等信息。

## 题目Prompt

In extra_place_catcher.py, I want you to implement a new column to each entry called 'Expected Value (£)'. This should estimate the expected value of a bet if we assume the only profitable outcome is that the horse finishes exactly 5th (triggering the extra place payout, but not winning or placing otherwise) and then round the results to 2 d.p. And also, currently horses are ranked by bet rating of 0 - 100, however, if two or more horses have a Bet rating of 100, id like you to break their tie using 'EP Probability'. The horse with the higher EP probability should receive the better (lower) rank, and all other ranking logic should remain as they are. Don't modify any other logic in my script.

## PR链接
待创建
