from flask import Flask, request, jsonify
import logging
import time
import json
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)
logger = logging.getLogger(__name__)

# Datadog APM integration (optional - requires ddtrace)
try:
    from ddtrace import patch_all
    patch_all()
    logger.info("Datadog APM initialized")
except ImportError:
    logger.info("Datadog APM not available - install ddtrace for full monitoring")

@app.route('/')
def home():
    """Home page endpoint"""
    logger.info("Index page accessed")
    return "Welcome to Datadog-monitored Flask App!"

@app.route('/compute')
def compute():
    """Computation endpoint that performs a calculation"""
    logger.info("Compute endpoint called")
    
    start_time = time.time()
    
    # Perform computation
    result = sum(i * 2 for i in range(100000))
    
    duration = time.time() - start_time
    logger.info(f"Computation complete in {duration:.3f} seconds")
    
    return f"Computation result: {result}, Duration: {duration:.2f}s"

@app.route('/error')
def error():
    """Error endpoint for testing error monitoring"""
    logger.warning("Error endpoint triggered intentionally.")
    raise Exception("Simulated error for Datadog monitoring!")

@app.route('/api/data', methods=['POST'])
def api_data():
    """API endpoint that receives JSON data"""
    try:
        data = request.get_json()
        logger.info(f"Received data: {data}")
        
        return jsonify({
            "status": "success",
            "message": "Data received",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error processing data: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.url}")
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    logger.info("Flask application started")
    
    # Run the application
    # Note: In production, use a proper WSGI server like Gunicorn
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False  # Set to True for development
    )