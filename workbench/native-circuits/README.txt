ReproGrid | PHIL 原生电路工程

17 篇论文，74 个可编辑工程。
按 DOI 在 index.json 查找工程、支持范围、文献链接和资料缺口。在 PHIL 电力电子工作台中打开 .peproj.json，可编辑元件和接线，再运行求解。每个工程旁的 receipt.json 提供工程摘要、步长减半和原步长的测量结果，以及重新打开时的完整波形摘要。部分工程是方程等效、子电路、压力试验或工作点不匹配的对照。实验台架及原文结论请按所列范围使用。

ReproGrid native electrical workbench cases
Look up a DOI in index.json. Open its project in the PHIL power-electronics workbench. Each receipt distinguishes the measured response from paper or independent references. For a command-line replay, set REBUILDIEEE_EMT_STUDIO to the installed workbench directory and run node replay.cjs followed by the path to an extracted project. The runner reports whether the complete output is byte-identical to the recorded trace. The installed workbench includes its own simulator and kernel.
