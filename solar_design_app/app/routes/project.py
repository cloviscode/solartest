from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Project
from datetime import date

# Define the blueprint with the correct name
project_bp = Blueprint('project', __name__)

@project_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_project():
    if request.method == 'POST':
        project = Project(
            user_id=current_user.id,
            name=request.form['name'],
            location=request.form.get('location'),
            project_type=request.form.get('project_type'),
            description=request.form.get('description'),
            date=date.today()
        )
        db.session.add(project)
        db.session.commit()
        flash('Project created successfully')
        return redirect(url_for('project.detail', id=project.id))
    return render_template('project_form.html', title='New Project')

@project_bp.route('/<int:id>')
@login_required
def detail(id):
    project = Project.query.get_or_404(id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    return render_template('project_detail.html', project=project)

@project_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    project = Project.query.get_or_404(id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        project.name = request.form['name']
        project.location = request.form.get('location')
        project.project_type = request.form.get('project_type')
        project.description = request.form.get('description')
        db.session.commit()
        flash('Project updated')
        return redirect(url_for('project.detail', id=project.id))
    return render_template('project_form.html', project=project, title='Edit Project')

@project_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    project = Project.query.get_or_404(id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    db.session.delete(project)
    db.session.commit()
    flash('Project deleted')
    return redirect(url_for('dashboard.index'))