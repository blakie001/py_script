from http.server import HTTPServer, BaseHTTPRequestHandler
from config.db_config import connectDB
from psycopg2.extras import DictCursor
import json

HOST='localhost'
PORT=3000

class MyHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status_code= 200):
        self.send_response(status_code)
        self.send_header("Content-type", "application/json")
        self.end_headers()

    def _parse_json_body(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        return json.loads(post_data)


    def do_POST(self):
        if self.path == '/courses':
            try:
                
                input_data = self._parse_json_body()

                required_fields = ['name', 'description', 'course_type', 'status']
                if not all(field in input_data for field in required_fields):
                    self._set_headers(400)
                    raise ValueError("Missing required fields")
                
                con = connectDB()
                if con is None:
                    raise Exception("DataBase Connection Failed")
                
                cursor = con.cursor(cursor_factory=DictCursor)
                cursor.execute("insert into courses (name, description, course_type, status) values (%s, %s, %s, %s) returning *", 
                               (input_data['name'], input_data['description'], input_data['course_type'], input_data['status']))
                
                new_course = cursor.fetchone()
                con.commit()
                
                self._set_headers(201)
                self.wfile.write(json.dumps({
                    "status": "success",
                    "data": dict(new_course)
                }).encode())
                
            except Exception as error:
                self.send_error(500, str(error))
            
            finally:
                if cursor:
                    cursor.close()
                if con:
                    con.close()



    def do_GET(self):
        if self.path == '/courses':
            try:
                con = connectDB()
                if con is None:
                    raise Exception("Database Connection Failed")
                
                cursor = con.cursor(cursor_factory = DictCursor)

                cursor.execute("select * from courses")
                courses = cursor.fetchall()

                self._set_headers()
                self.wfile.write(json.dumps(courses).encode())
                
                cursor.close()
                con.close()

            except Exception as error:
                self.send_error(500, str(error))
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({
                "error": "Endpoint Not Found"
            }).encode())

    
    def do_PUT(self):
        if self.path.startswith("/courses/"):
            try:
                course_id = self.path.split('/')[-1]
                if not course_id:
                    raise Exception("Invalid Course Id")

                input_data = self._parse_json_body()
                required_fields = ['name', 'description', 'course_type', 'status']
                if not all(field in input_data for field in required_fields):
                    self._set_headers(400)
                    self.wfile.write(json.dumps({
                        "error": "Missing required fields",
                        "required": required_fields
                    }).encode())
                    return
                try:
                    con = connectDB()
                    if con is None:
                        raise Exception("Database Connection Failed")
                    
                    cursor = con.cursor(cursor_factory=DictCursor)
                    cursor.execute("update courses set name = %s, description = %s, course_type = %s, status = %s where id = %s returning *",
                                   (input_data['name'], input_data['description'], input_data['course_type'], input_data['status'], course_id))

                    updated_course = cursor.fetchone()
                    if not updated_course:
                        self._set_headers(404)
                        self.wfile.write(json.dumps({
                            "error": "Course not found"
                        }).encode())
                        return
                    
                    con.commit()

                    self._set_headers(200)
                    self.wfile.write(json.dumps({
                        "status": "success",
                        "data": dict(updated_course)
                    }).encode())
                
                except Exception as error:
                    self.send_error(500, str(error))

            except Exception as error:
                self.send_error(500, str(error))

    def do_DELETE(self):
        if self.path.startswith("/courses/"):
            try:
                course_id = self.path.split("/")[-1]
                if not course_id:
                    raise Exception("invalid Course Id")
                
                con = connectDB()
                if con is None:
                    raise Exception("Database Connection Failed")

                cursor = con.cursor(cursor_factory = DictCursor)
                cursor.execute("delete from courses where id = %s returning *", (course_id, ))

                self._set_headers(203)
                self.wfile.write(json.dumps({
                    "status" : "deleted"
                }).encode())
                con.commit()
            
            except Exception as error:
                self.send_error(500, str(error))



if __name__ == '__main__':
    server = HTTPServer((HOST, PORT), MyHandler)
    print(f"Server is Running at {PORT}")
    server.serve_forever()