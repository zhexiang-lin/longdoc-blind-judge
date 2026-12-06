# longdoc-blind-judge

Multi-agent blind rubric evaluation engine built on xAI `grok-4.7`. Places long-form manuscripts or technical specifications in a shared system prefix so independent evaluator personas hit automatic prompt caching while scoring structure, domain consistency, and clarity.

## Quickstart
```bash
export XAI_API_KEY="your_api_key"
python3 blind_judge.py --file spec.md
python3 blind_judge.py --dry-run
```

## License
MIT
