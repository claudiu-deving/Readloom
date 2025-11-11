#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Integrations API routes.
Defines all integration endpoints.
"""

from flask import Blueprint, jsonify
from backend.base.logging import LOGGER

from .home_assistant import get_ha_sensor_data, get_ha_setup_instructions
from .homarr import get_homarr_dashboard_data, get_homarr_setup_info

# Create routes blueprint
integrations_routes = Blueprint('integrations_routes', __name__)


@integrations_routes.route('/api/integrations/home-assistant', methods=['GET'])
def get_home_assistant_data():
    """Get Home Assistant integration data."""
    try:
        data, status = get_ha_sensor_data()
        return jsonify(data), status
    except Exception as e:
        LOGGER.error(f"Error getting Home Assistant data: {e}")
        return jsonify({"error": str(e)}), 500


@integrations_routes.route('/api/integrations/home-assistant/setup', methods=['GET'])
def get_home_assistant_setup():
    """Get Home Assistant setup instructions."""
    try:
        instructions, status = get_ha_setup_instructions()
        return jsonify(instructions), status
    except Exception as e:
        LOGGER.error(f"Error getting Home Assistant setup: {e}")
        return jsonify({"error": str(e)}), 500


@integrations_routes.route('/api/integrations/homarr', methods=['GET'])
def get_homarr_data_endpoint():
    """Get Homarr integration data."""
    try:
        data, status = get_homarr_dashboard_data()
        return jsonify(data), status
    except Exception as e:
        LOGGER.error(f"Error getting Homarr data: {e}")
        return jsonify({"error": str(e)}), 500


@integrations_routes.route('/api/integrations/homarr/setup', methods=['GET'])
def get_homarr_setup_endpoint():
    """Get Homarr setup instructions."""
    try:
        instructions, status = get_homarr_setup_info()
        return jsonify(instructions), status
    except Exception as e:
        LOGGER.error(f"Error getting Homarr setup: {e}")
        return jsonify({"error": str(e)}), 500
