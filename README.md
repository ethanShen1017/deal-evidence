# Deal evidence

An offline review tool for claims about AI labs and startup transactions. When a company announces a signed acquisition agreement, can a researcher label the acquisition closed? This example holds that claim until the source supports the stated transaction stage.

This repository translates a two-pass research exercise into a **new, independent Python implementation**. The original exercise assembled an announcement table and a short memo, then expanded the set of labs and tracked reporting separately. All names, dates, documents and cases here are fictional. No original research rows, findings or source material are included.

## Quick start

Use Python 3.11 or later. The standard library is sufficient. From this directory run

```sh
python deals.py
python deals.py --mode expanded
python -m unittest -v
```

The first command reviews core labs only. The second applies the same evidence standard across both groups and separately identifies media leads. Each prints a JSON report to standard output. To review your own coded file use `python deals.py local/candidates.json --mode expanded`. Invalid input exits with status 2. The program works without network access.

## How the research proceeds

1. **Define scope.** Fix an inclusive announcement window, the core labs and a separate group of optional labs. Check whether the counterparty is an AI startup. A large supplier agreement can be relevant to another question while falling outside this study.
2. **Identify the event.** Record activity, business model, transaction kind and stage. Preserve month precision when that is all the evidence provides. Use `Undisclosed` for unknown commercial terms. Write one to three possible motives in `hypotheses`, separate from observed facts.
3. **Audit the source.** A reviewer checks the direct document and records whether it was accessible, named both parties, and supported the precise event. A lab, startup or actual participating investor can provide primary evidence. A generic investor profile cannot. An accessible page alone proves very little.
4. **Build the core table.** Keep participant-supported claims as confirmed. Hold news-only claims for follow-up. Examine omissions as carefully as inclusions, including undated statements and reports about a team joining without a stated acquisition.
5. **Expand and compare.** Add stretch labs with the same bar. Direct media reports can become unconfirmed leads. Keep these in a separate queue and revisit them if new evidence appears. The reason and document reference in each output row support that review.
6. **Write the memo.** Group only confirmed observations by transaction kind. State the sample window, selection bias, undisclosed terms and alternate explanations. A pattern in announcements provides little information about undisclosed deals or the frequency of deals in the wider market.

## Read the example

| Case | Core | Expanded | Deciding observation |
| --- | --- | --- | --- |
| A | Confirmed | Confirmed | A participating investor describes the investment |
| B | Held | Unconfirmed | Only a direct publisher report supports the partnership |
| C | Held | Held | The source confirms agreement, the row claims closing |
| D | Outside core | Confirmed | A lab announces a team move within the specified month |
| E | Outside core | Excluded | The counterparty falls outside startup scope |

Only A and D contribute to the expanded `confirmed_by_kind` counts. Try changing C's candidate stage from `closed` to `agreed` in a local copy of [example.json](example.json). Its evidence then matches the narrower assertion.

## Input and review boundary

[deals.py](deals.py) takes a JSON object with `start`, `end` and `candidates`. See [the tests](test_deals.py) for examples of missing dates, boundary months and duplicate evidence.

- Use calendar dates in `YYYY-MM-DD` or `YYYY-MM` format. A month that overlaps just part of the window requires review. Use JSON `null` for missing dates. A source must have a known publication period ending by the cutoff.
- Record `scope` as `core` or `stretch`. Valid kinds include `investment`, `acquisition`, `partnership`, `team_move`, `license`, `joint_venture` and `unclear`. Stages are `announced`, `agreed` or `closed`. One row represents one assertion.
- Assign a local document reference to each source. Valid publisher codes are `lab`, `startup`, `participating_investor`, `news` or `other`. The three review flags must be JSON booleans. Keep source documents outside this package.
- One qualifying participant document suffices under this rule. Conflicting reports require human review. The tool does not verify sources, infer legal terms, identify entity aliases or resolve overlapping records across stages. Exact event duplicates and repeated IDs fail validation. Review near-duplicates manually before interpreting counts.

## 中文快速开始

使用 Python 3.11 或更高版本，在项目目录运行 `python deals.py` 查看核心样本，运行 `python deals.py --mode expanded` 查看扩展样本。执行 `python -m unittest -v` 可测试日期、来源、重复项和交易阶段。

示例均为虚构。先由研究者阅读资料并录入来源和证据，再由程序检查分类是否一致。仅有媒体报道的线索单列，只有参与方直接支持的交易才进入分类统计。动机保留为待验证假设，未知的商业条款应标为未披露。

## Related work

[Project directory and development notes](https://github.com/ethanShen1017/engineering-projects) · [MIT license](LICENSE)
