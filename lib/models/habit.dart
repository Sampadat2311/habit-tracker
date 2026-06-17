class Habit {
  int? id;
  String name;
  String notes;
  DateTime date;
  bool isDone;
  int minutes;

  Habit({
    this.id,
    required this.name,
    this.notes = '',
    required this.date,
    this.isDone = false,
    this.minutes = 0,
  });

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'name': name,
      'notes': notes,
      'date': date.toIso8601String(),
      'isDone': isDone ? 1 : 0,
      'minutes': minutes,
    };
  }

  factory Habit.fromMap(Map<String, dynamic> map) {
    return Habit(
      id: map['id'],
      name: map['name'],
      notes: map['notes'] ?? '',
      date: DateTime.parse(map['date']),
      isDone: map['isDone'] == 1,
      minutes: map['minutes'] ?? 0,
    );
  }
}