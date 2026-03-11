# PDF Document Translation with Azure AI Translator

> **Disclaimer:** Provided diagrams, documents, and code are provided AS IS without warranty of any kind and should not be interpreted as an offer or commitment on the part of Microsoft, and Microsoft cannot guarantee the accuracy of any information presented. MICROSOFT MAKES NO WARRANTIES, EXPRESS OR IMPLIED, IN THIS DIAGRAM(s) DOCUMENT(s) CODE SAMPLE(s).

Translate PDF documents between languages using Azure AI Translator's batch document translation API. The translated PDF preserves the original layout and formatting.

PDFs require the batch (async) API because translation involves OCR and layout reconstruction. The synchronous API only supports XML-based formats like .docx and .pptx.

## Prerequisites

- Python 3.9+
- An Azure AI Services or Translator resource ([create one](https://learn.microsoft.com/azure/ai-services/translator/create-translator-resource))
- An Azure Storage account with two blob containers (source and target)
- `az login` completed (or a managed identity configured)
- The `Cognitive Services User` role on the Translator resource for your identity
- SAS tokens for both storage containers (read+list on source, write+list on target)

## Setup

```bash
pip install requests azure-identity
```

## Usage

1. Update `translate_document.py` with your Translator endpoint and blob storage URLs (with SAS tokens)
2. Set `SOURCE_LANG` and `TARGET_LANG`
3. Upload PDFs to your source blob container
4. Run:

```bash
python translate_document.py
```

The script submits the batch job and polls until completion. Translated PDFs appear in the target container.

Supported language codes: https://aka.ms/TranslatorLanguageCodes

## How it works

The script calls the [batch document translation endpoint](https://learn.microsoft.com/azure/ai-services/translator/document-translation/how-to-guides/use-rest-api-programmatically). It points at a source blob container, translates every document in it, and writes results to a target container. The batch API handles OCR, text extraction, and layout reconstruction for PDFs. Authentication uses Entra ID (via `DefaultAzureCredential`), so no API keys are stored in code.

## Cost

Document Translation (S1) is $15 per million characters. The script prints the character count and estimated cost from the job summary.

## Resources

- [Document Translation overview](https://learn.microsoft.com/azure/ai-services/translator/document-translation/overview)
- [Supported file formats](https://learn.microsoft.com/azure/ai-services/translator/document-translation/overview#supported-document-formats)
- [Batch translation REST API guide](https://learn.microsoft.com/azure/ai-services/translator/document-translation/how-to-guides/use-rest-api-programmatically)
