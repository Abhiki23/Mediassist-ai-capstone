"""Module 5: Multimodal AI for medical reports, lab screenshots, and scanned prescriptions.

Supports BLIP (Hugging Face local), LLaVA (via Ollama), and OpenAI Vision API fallback.
"""
from __future__ import annotations

import base64
import logging
from pathlib import Path
from typing import Any, Dict

from PIL import Image

from src.config import get_settings

logger = logging.getLogger("mediassist.multimodal")


class MedicalVisionAnalyzer:
    """Extracts medicines, diagnoses, observations, and dates from uploaded medical images."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._blip_processor = None
        self._blip_model = None

    def _load_blip(self) -> None:
        if self._blip_model is None:
            from transformers import BlipForConditionalGeneration, BlipProcessor

            logger.info("Loading BLIP model: %s", self.settings.blip_model_id)
            self._blip_processor = BlipProcessor.from_pretrained(self.settings.blip_model_id)
            self._blip_model = BlipForConditionalGeneration.from_pretrained(
                self.settings.blip_model_id
            )

    def analyze_image(self, image_path: str, user_prompt: str = "") -> Dict[str, Any]:
        """Run vision-language extraction based on configured backend (blip | llava_ollama | openai_vision)."""
        path = Path(image_path)
        if not path.exists():
            return {"error": f"Image not found: {image_path}"}

        backend = self.settings.vision_backend
        if backend == "llava_ollama":
            return self._analyze_with_llava_ollama(path, user_prompt)
        if backend == "openai_vision" and self.settings.openai_api_key:
            return self._analyze_with_openai_vision(path, user_prompt)
        return self._analyze_with_blip(path)

    def _analyze_with_blip(self, path: Path) -> Dict[str, Any]:
        self._load_blip()
        image = Image.open(path).convert("RGB")
        inputs = self._blip_processor(
            image, text="a medical document showing", return_tensors="pt"
        )
        out = self._blip_model.generate(**inputs, max_new_tokens=80)
        caption = self._blip_processor.decode(out[0], skip_special_tokens=True)
        return {
            "backend": "blip",
            "filename": path.name,
            "extracted_summary": caption,
            "note": "For full OCR/handwritten prescription extraction, switch VISION_BACKEND=llava_ollama or openai_vision.",
        }

    def _analyze_with_llava_ollama(self, path: Path, user_prompt: str) -> Dict[str, Any]:
        import httpx

        b64_img = base64.b64encode(path.read_bytes()).decode("utf-8")
        prompt = (
            "You are a clinical document vision extractor. Extract in structured bullet points: "
            "1) Medicines & Dosages, 2) Diagnoses, 3) Key Lab Values / Abnormalities, 4) Dates. "
            f"Additional user focus: {user_prompt}"
        )
        resp = httpx.post(
            f"{self.settings.ollama_base_url}/api/generate",
            json={
                "model": self.settings.llava_model_name,
                "prompt": prompt,
                "images": [b64_img],
                "stream": False,
            },
            timeout=300.0,
        )
        resp.raise_for_status()
        return {
            "backend": "llava_ollama",
            "filename": path.name,
            "extracted_summary": resp.json().get("response", ""),
        }

    def _analyze_with_openai_vision(self, path: Path, user_prompt: str) -> Dict[str, Any]:
        from openai import OpenAI

        b64_img = base64.b64encode(path.read_bytes()).decode("utf-8")
        client = OpenAI(api_key=self.settings.openai_api_key)
        resp = client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Extract Medicines, Dosages, Diagnoses, Lab Observations, and Dates "
                                f"from this medical image. Focus: {user_prompt}"
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{b64_img}"},
                        },
                    ],
                }
            ],
            max_tokens=600,
        )
        return {
            "backend": "openai_vision",
            "filename": path.name,
            "extracted_summary": resp.choices[0].message.content or "",
        }
