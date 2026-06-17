import 'package:flutter/material.dart';
import '../models/habit.dart';
import '../database/database_helper.dart';

class StatsScreen extends StatefulWidget {
  const StatsScreen({super.key});

  @override
  State<StatsScreen> createState() => _StatsScreenState();
}

class _StatsScreenState extends State<StatsScreen> {
  List<Habit> habits = [];

  @override
  void initState() {
    super.initState();
    _loadHabits();
  }

  Future<void> _loadHabits() async {
    final data = await DatabaseHelper.instance.getAllHabits();
    setState(() {
      habits = data;
    });
  }

  @override
  Widget build(BuildContext context) {
    final total = habits.length;
    final completed = habits.where((h) => h.isDone).length;
    final totalMinutes = habits.fold<int>(0, (sum, h) => sum + h.minutes);

    return Scaffold(
      appBar: AppBar(title: const Text('Stats')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Total habits: $total', style: const TextStyle(fontSize: 18)),
                    const SizedBox(height: 8),
                    Text('Completed: $completed', style: const TextStyle(fontSize: 18)),
                    const SizedBox(height: 8),
                    Text('Total time spent: $totalMinutes min', style: const TextStyle(fontSize: 18)),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            const Text('History', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            Expanded(
              child: ListView.builder(
                itemCount: habits.length,
                itemBuilder: (context, index) {
                  final habit = habits[index];
                  return ListTile(
                    leading: Icon(
                      habit.isDone ? Icons.check_circle : Icons.circle_outlined,
                      color: habit.isDone ? Colors.green : Colors.grey,
                    ),
                    title: Text(habit.name),
                    subtitle: Text(
                      '${habit.date.day}/${habit.date.month}/${habit.date.year} • ${habit.minutes} min',
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}