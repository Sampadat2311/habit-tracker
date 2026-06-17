import 'package:flutter/material.dart';
import '../models/habit.dart';
import '../database/database_helper.dart';
import 'add_habit_screen.dart';
import 'stats_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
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

  Future<void> _toggleDone(Habit habit) async {
    habit.isDone = !habit.isDone;
    await DatabaseHelper.instance.updateHabit(habit);
    _loadHabits();
  }

  Future<void> _deleteHabit(int id) async {
    await DatabaseHelper.instance.deleteHabit(id);
    _loadHabits();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Habit Tracker'),
        actions: [
          IconButton(
            icon: const Icon(Icons.bar_chart),
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => const StatsScreen()),
              );
            },
          ),
        ],
      ),
      body: habits.isEmpty
          ? const Center(child: Text('No habits yet. Tap + to add one.'))
          : ListView.builder(
              itemCount: habits.length,
              itemBuilder: (context, index) {
                final habit = habits[index];
                return Card(
                  margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  child: ListTile(
                    leading: Checkbox(
                      value: habit.isDone,
                      onChanged: (_) => _toggleDone(habit),
                    ),
                    title: Text(habit.name),
                    subtitle: Text(
                      '${habit.notes.isNotEmpty ? habit.notes + ' • ' : ''}${habit.minutes} min',
                    ),
                    trailing: IconButton(
                      icon: const Icon(Icons.delete, color: Colors.red),
                      onPressed: () => _deleteHabit(habit.id!),
                    ),
                  ),
                );
              },
            ),
      floatingActionButton: FloatingActionButton(
        onPressed: () async {
          await Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const AddHabitScreen()),
          );
          _loadHabits();
        },
        child: const Icon(Icons.add),
      ),
    );
  }
}