from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from complaint_service import ComplaintService
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Initialize complaint service
complaint_service = ComplaintService()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/complaints')
def complaints():
    return render_template('complaints.html')

@app.route('/api/complaints')
def get_complaints():
    try:
        complaints_data = complaint_service.get_all_complaints()
        
        # Convert ObjectId to string for JSON serialization
        for complaint in complaints_data:
            complaint['_id'] = {'$oid': str(complaint['_id'])}
            if 'created_at' in complaint:
                complaint['created_at'] = {'$date': complaint['created_at'].isoformat()}
            if 'resolved_at' in complaint:
                complaint['resolved_at'] = {'$date': complaint['resolved_at'].isoformat()}
        
        return jsonify({
            'success': True,
            'complaints': complaints_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to retrieve complaints: {str(e)}'
        }), 500

@app.route('/api/complaints/<complaint_id>/resolve', methods=['POST'])
def resolve_complaint(complaint_id):
    try:
        resolution_time = request.form.get('resolution_time')
        satisfaction_level = request.form.get('satisfaction_level')
        
        # Validate input
        if not resolution_time or not satisfaction_level:
            return jsonify({
                'success': False,
                'message': 'Resolution time and satisfaction level are required'
            }), 400
        
        try:
            resolution_time = int(resolution_time)
            satisfaction_level = int(satisfaction_level)
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid resolution time or satisfaction level'
            }), 400
        
        if satisfaction_level < 1 or satisfaction_level > 5:
            return jsonify({
                'success': False,
                'message': 'Satisfaction level must be between 1 and 5'
            }), 400
        
        # Update complaint
        success = complaint_service.update_complaint_resolution(
            complaint_id, resolution_time, satisfaction_level
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Complaint resolved successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Complaint not found or already resolved'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to resolve complaint: {str(e)}'
        }), 500

@app.route('/submit-complaint', methods=['POST'])
def submit_complaint():
    try:
        # Get form data
        customer_id = request.form.get('customer_id', '').strip()
        issue_type = request.form.get('issue_type', '').strip()
        description = request.form.get('description', '').strip()
        
        # Validate input data
        errors = complaint_service.validate_complaint_data(customer_id, issue_type, description)
        
        if errors:
            return jsonify({
                'success': False,
                'message': '; '.join(errors)
            }), 400
        
        # Add complaint to database
        complaint_id = complaint_service.add_complaint(customer_id, issue_type, description)
        
        return jsonify({
            'success': True,
            'complaint_id': str(complaint_id),
            'message': 'Complaint submitted successfully!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/api/analytics')
def get_analytics():
    try:
        # Get analytics data
        analytics_data = complaint_service.analyze_resolution_time_and_satisfaction()
        
        # Get summary statistics
        all_complaints = complaint_service.get_all_complaints()
        
        summary = {
            'total': len(all_complaints),
            'open': len([c for c in all_complaints if c['status'] == 'open']),
            'closed': len([c for c in all_complaints if c['status'] == 'closed']),
            'issue_types': {}
        }
        
        # Count issue types
        for complaint in all_complaints:
            issue_type = complaint.get('issue_type', 'Unknown')
            summary['issue_types'][issue_type] = summary['issue_types'].get(issue_type, 0) + 1
        
        return jsonify({
            'success': True,
            'analytics': analytics_data,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to retrieve analytics: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True)