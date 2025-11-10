#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
API endpoints for AI provider management and testing.
"""

from flask import Blueprint, jsonify, request
from backend.base.logging import LOGGER

# Create API blueprint
ai_providers_api_bp = Blueprint('api_ai_providers', __name__)

# Log that the blueprint was created
LOGGER.info("AI Providers API blueprint created")


@ai_providers_api_bp.route('/test-ai-providers', methods=['POST'])
def test_ai_provider():
    """Test an AI provider.
    
    Request body:
        {
            "provider": "groq"
        }
        
    Returns:
        Response: Test result.
    """
    LOGGER.info("test_ai_provider endpoint called")
    try:
        data = request.json or {}
        provider = data.get('provider', '').lower()
        LOGGER.info(f"Testing provider: {provider}")
        
        if not provider:
            return jsonify({"error": "Missing provider name"}), 400
        
        # Reinitialize AI providers to pick up any new API keys
        from backend.features.ai_providers.manager import initialize_ai_providers
        LOGGER.info(f"Reinitializing AI providers to pick up new configuration...")
        manager = initialize_ai_providers()
        
        provider_obj = manager.get_provider(provider)
        
        if not provider_obj:
            return jsonify({"error": f"Provider {provider} not found"}), 404
        
        if not provider_obj.is_available():
            return jsonify({"error": f"Provider {provider} is not available. Please configure API key or check server status."}), 400
        
        # Try to extract metadata for a test manga
        LOGGER.info(f"Testing {provider} provider with 'Attack on Titan'...")
        metadata = provider_obj.extract_manga_metadata("Attack on Titan", known_chapters=139)
        
        if metadata:
            LOGGER.info(f"✓ {provider} provider test successful!")
            return jsonify({
                "message": f"✓ {provider.capitalize()} provider is working!",
                "metadata": {
                    "title": metadata.title,
                    "volumes": metadata.volumes,
                    "chapters": metadata.chapters,
                    "status": metadata.status,
                    "confidence": metadata.confidence
                }
            })
        else:
            LOGGER.warning(f"{provider} provider returned no metadata")
            return jsonify({"error": f"Provider {provider} returned no metadata"}), 500
    
    except Exception as e:
        LOGGER.error(f"Error testing AI provider: {e}")
        import traceback
        LOGGER.error(traceback.format_exc())
        return jsonify({"error": f"Test failed: {str(e)}"}), 500
