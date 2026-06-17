document.addEventListener('DOMContentLoaded', function(){
	const addStudentForm = document.getElementById('add-student-form');
	const studentsTable = document.getElementById('students-table');
	const studentsTbody = document.getElementById('students-tbody');
	let students = [];
	addStudentForm.addEventListener('submit', function(e){
		e.preventDefault();
		const name = document.getElementById('name').value;
		const age = document.getElementById('age').value;
		const grade = document.getElementById('grade').value;
		const student = {
			name: name,
			age: age,
			grade: grade
		};
		students.push(student);
		const row = document.createElement('tr');
		const nameCell = document.createElement('td');
		const ageCell = document.createElement('td');
		const gradeCell = document.createElement('td');
		nameCell.textContent = name;
		ageCell.textContent = age;
		gradeCell.textContent = grade;
		row.appendChild(nameCell);
		row.appendChild(ageCell);
		row.appendChild(gradeCell);
		studentsTbody.appendChild(row);
		addStudentForm.reset();
	});
});